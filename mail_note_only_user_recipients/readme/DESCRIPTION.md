A chatter note (*Log note*) is an internal message, but when the recipients are
selected explicitly — for example because the composer pre-fills the followers
of the record — Odoo emails the note to every selected partner, including the
contacts that have no Odoo user.

This module keeps chatter notes on the partners owning an active Odoo user:
followers and recipients that have no user no longer receive the note by email,
while an internal or portal user still does, as before. Every comment message
with the note subtype is filtered the same way, the chatter composer being the
usual source.

Comments and messages are not affected, and a notification sent on purpose
(assignation, calendar invitation) still reaches the partners it is addressed
to.
