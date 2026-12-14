# What is already known about the app

Only what `tree` and the driver's README don't tell. Found something new that cost time? Add it here.

## Made-up data

The sheet is called "Planilha de teste" and is the same every time the app opens.

| Where | Try | Gives |
|---|---|---|
| Products | 07/12/2026 to 13/12/2026 | 3 orders, 80 items, 3 products |
| Products | 21/12/2026 to 27/12/2026 | The free-text column: `5 Trufa // 3 Pirulito` added to the order |
| Products | 28/12/2026 to 03/01/2027 | "Brownie" and "brownie" counted as one product |
| Products | 01/01/2020 to 02/01/2020 | No orders: everything zero |
| Deliveries | 08/12/2026 | 2 deliveries, 1 pending payment of R$ 50,00 |
| Deliveries | 07/12/2026 | 1 delivery, nothing pending |
| Deliveries | 11/01/2027 | 5 deliveries of 3 kinds, some pending, one overpaid |

Orders of the Meta screen. The payment date is relative to today, so they never expire:

| Order | State |
|---|---|
| `91001,0` | Ready to send |
| `91002,0` | Already sent |
| `91003,0` / `91004,0` | Last day of the 7-day window / one day late |
| `91005,0` | No payment date |
| `91006,0` | No phone and no e-mail: can't be sent |
| `91007,0` / `91008,0` | Only phone, with data missing / only e-mail |
| `91009,0` | Total of zero |

## Requests

| Action | Request |
|---|---|
| Opening, or choosing a certificate | `POST /auth` (its body is never shown) |
| Products | `GET /orders?start=&end=` |
| Deliveries | `GET /orders/deliveries?date=` and `GET /orders/payments-pendent?date=`, at the same time |
| Meta, search and send | `GET /orders/<number>` and `PUT /orders/<number>/conversion` |
| Using a sheet, removing the one in use | `PUT /sheet/<id>`, `DELETE /sheet` |

An order number carries its comma in the path as `%2C`; `respond GET "/orders/*"` matches it, and also
matches the two requests of Deliveries.

## Errors

An error is `{"code", "user_message", "dev_message"}` with a 4xx or 5xx status. Sheet errors start with
`DS`, the ones of an order's conversion with `CV`, the Meta's with `MT`. Useful with `respond`:

| Code | Status | Case |
|---|---|---|
| `DS06` | 503 | No internet |
| `DS10` / `DS11` | 404 / 403 | Sheet not found / no permission |
| `DS14` | 429 | Too many reads in a minute |
| `DS18` | 503 | No certificate or no sheet configured |
| `MT03` / `MT04` | 401 / 502 | Meta token refused / order refused |

A status with no body becomes "Erro NET", the message for anything the app doesn't recognise.

## Behaviour that looks like a bug and isn't

- After a failed query the previous result stays on the screen.
- "Limpar" is disabled while a query runs.
- Removing the sheet in use leaves the app with no sheet: no other takes over.
- A sheet is not checked when it is connected; a wrong one fails at the first query.
- Order numbers end in `,0`: that is how the sheet returns them.

## With real data

- The first query takes several seconds, nearly all of it waiting for Google.
- The certificate has to be stored in a file: in this mode the keychain is never read.
