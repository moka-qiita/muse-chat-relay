# hatch-relay

Generic relay page: validates a chat UUID passed in the URL fragment
(#t=<uuid>, never sent to the server) and redirects to
hatch://thread/<uuid> after 0.6s, with a manual fallback button.

No storage, no analytics, no external resources. Invalid values go nowhere.
