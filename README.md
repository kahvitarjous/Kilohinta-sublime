# Kilohinta for Sublime Text

Compare grocery offers by price per kilo (kilohinta, EUR/kg) without leaving the editor. Pack sizes differ (450 g vs 500 g coffee bags are the classic Finnish example), so the shelf price alone does not tell you which offer is cheaper.

## Commands

- **Kilohinta: Calculate Price Per Kilo** - prompts for the shelf price and pack weight, inserts e.g. `12,20 €/kg` at the cursor.
- **Kilohinta: Compare Selected Offers** - select lines in the form `Name; price; weight`, for example:

  ```
  Coffee A; 6,00; 500 g
  Coffee B; 5,49; 450 g
  Coffee C; 11,00; 1 kg
  ```

  and the command inserts the offers ranked cheapest EUR/kg first (Coffee C 11,00 €/kg, Coffee A 12,00 €/kg, Coffee B 12,20 €/kg).

Finnish decimal commas and `g`/`kg` weights are accepted.

Live calculator: [Kahvi Tarjous kilohintalaskuri](https://kahvitarjous.com/kahvin-kilohinta/)

Maintainer: Kahvi Tarjous <support@kahvitarjous.com>. MIT license.
