from collections import defaultdict

from odoo import models
from odoo.tools import float_round, get_lang


class GetIntrastatInfo(models.AbstractModel):
    _name = "get.intrastat.info"
    _description = "Get Intrastat Info"

    def _get_info(
        self,
        product_id,
        quantity,
        price_subtotal,
        lang_code,
        intrastat_info=None,
    ):
        """Add the Intrastat info of a line to the moving totals.

        ``intrastat_info`` is keyed by HS code and country of origin, so that the
        same HS code coming from different countries is never merged.
        """
        if intrastat_info is None:
            intrastat_info = {}
        # if the country of origin is not found in the product, get it from the first
        # seller of the product and eventually from the current company
        lang = self.env["res.lang"].browse(get_lang(self.env, lang_code=lang_code).id)
        precision_weight_digits = (
            self.env["decimal.precision"].search([("name", "=", "Stock Weight")]).digits
        )
        country_name = (
            product_id.intrastat_country_origin_id
            and product_id.intrastat_country_origin_id.with_context(lang="en_US").name
            or product_id.seller_ids
            and product_id.seller_ids[0]
            .partner_id.country_id.with_context(lang="en_US")
            .name
            or self.env.user.company_id.country_id.with_context(lang="en_US").name
            or "MISSING"
        )
        weight = float_round(
            product_id.weight * quantity,
            precision_digits=precision_weight_digits,
        )
        hs_code = "MISSING"
        if product_id.intrastat_code_id:
            hs_code = product_id.intrastat_code_id.name
        intrastat_text = f"\nHS CODE: {hs_code} "
        totals = intrastat_info.setdefault(
            (hs_code, country_name), {"weight": 0, "price_subtotal": 0}
        )
        intrastat_text += f"COUNTRY OF ORIGIN: {country_name} "
        totals["weight"] += weight
        weight = lang.format(
            f"%.{precision_weight_digits or 2}f",
            weight,
            grouping=True,
        )
        intrastat_text += f"NET WEIGHT: {weight} kg"
        totals["price_subtotal"] += price_subtotal
        return intrastat_text, intrastat_info

    def _get_narration(self, lang_code, currency_id, intrastat_info=None):
        """Render the moving totals as narration, one block per country of origin.

        The labels are not translated: the narration describes goods shipped abroad.
        """
        if intrastat_info is None:
            intrastat_info = {}
        lang = self.env["res.lang"].browse(get_lang(self.env, lang_code=lang_code).id)
        precision_weight_digits = (
            self.env["decimal.precision"].search([("name", "=", "Stock Weight")]).digits
        )

        def format_totals(label, totals):
            weight = lang.format(
                f"%.{precision_weight_digits or 2}f",
                totals["weight"],
                grouping=True,
            )
            price_subtotal = lang.format(
                "%.2f",
                currency_id.round(totals["price_subtotal"]),
                grouping=True,
            )
            return f"\n{label}: {weight} kg | {price_subtotal} {currency_id.symbol}"

        info_by_country = defaultdict(dict)
        for (hs_code, country_name), totals in intrastat_info.items():
            info_by_country[country_name][hs_code] = totals
        narration = "\nHS Codes:"
        grand_totals = {"weight": 0, "price_subtotal": 0}
        for country_name in sorted(info_by_country):
            country_totals = {"weight": 0, "price_subtotal": 0}
            narration += f"\n\n{country_name}"
            for hs_code in sorted(info_by_country[country_name]):
                totals = info_by_country[country_name][hs_code]
                for subtotals in (country_totals, grand_totals):
                    subtotals["weight"] += totals["weight"]
                    subtotals["price_subtotal"] += totals["price_subtotal"]
                narration += format_totals(hs_code, totals)
            narration += format_totals(f"TOTAL {country_name}", country_totals)
        if len(info_by_country) > 1:
            narration += "\n" + format_totals("GRAND TOTAL", grand_totals)
        return narration
