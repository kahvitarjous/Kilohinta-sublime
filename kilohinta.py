"""Kilohinta: compare grocery offers by price per kilo in Sublime Text.

Commands (Command Palette):
  Kilohinta: Calculate Price Per Kilo  - prompt for price and weight
  Kilohinta: Compare Selected Offers   - rank selected "name; price; grams" lines

Live calculator: https://kahvitarjous.com/kahvin-kilohinta/
"""
import re

try:
    import sublime
    import sublime_plugin
except ImportError:  # allow unit-testing the pure functions outside Sublime
    sublime = None
    sublime_plugin = None


def parse_price(text):
    """Parse a Finnish shelf price like '5,49 EUR' or '6.00' to float euros."""
    cleaned = str(text).strip().replace("\u20ac", "").replace("EUR", "")
    cleaned = cleaned.replace("\xa0", "").replace(" ", "").replace(",", ".")
    value = float(cleaned)
    if value < 0:
        raise ValueError("Price must not be negative.")
    return value


def parse_weight_grams(text):
    """Parse a pack weight like '500 g', '1 kg' or '0,45 kg' to grams."""
    cleaned = str(text).strip().lower().replace(" ", "").replace(",", ".")
    if cleaned.endswith("kg"):
        grams = float(cleaned[:-2]) * 1000.0
    elif cleaned.endswith("g"):
        grams = float(cleaned[:-1])
    else:
        grams = float(cleaned)
    if grams <= 0:
        raise ValueError("Weight must be positive.")
    return grams


def price_per_kilo(price, grams):
    """Return EUR per kilogram for a pack price and weight in grams."""
    if price < 0:
        raise ValueError("Price must not be negative.")
    if grams <= 0:
        raise ValueError("Weight must be positive.")
    return price / (grams / 1000.0)


def compare_offers(offers):
    """Rank (name, price, grams) offers cheapest EUR/kg first."""
    ranked = [
        (name, price, grams, price_per_kilo(price, grams))
        for name, price, grams in offers
    ]
    return sorted(ranked, key=lambda row: row[3])


def format_eur_per_kilo(value):
    """Format as Finnish '12,20 \u20ac/kg'."""
    return ("%.2f" % value).replace(".", ",") + " \u20ac/kg"


def parse_offer_line(line):
    """Parse 'Name; 5,49; 450 g' into (name, price, grams)."""
    parts = [p.strip() for p in re.split(r"[;\t]", line) if p.strip()]
    if len(parts) != 3:
        raise ValueError("Expected 'name; price; weight', got: %r" % line)
    return parts[0], parse_price(parts[1]), parse_weight_grams(parts[2])


if sublime_plugin is not None:

    class KilohintaCalculateCommand(sublime_plugin.TextCommand):
        """Prompt for shelf price and pack weight, insert the EUR/kg."""

        def run(self, edit):
            self.view.window().show_input_panel(
                "Shelf price (EUR, e.g. 5,49):", "", self._on_price, None, None)

        def _on_price(self, price_text):
            try:
                self.price = parse_price(price_text)
            except ValueError as exc:
                sublime.error_message("Kilohinta: %s" % exc)
                return
            self.view.window().show_input_panel(
                "Pack weight (e.g. 450 g or 1 kg):", "", self._on_weight, None, None)

        def _on_weight(self, weight_text):
            try:
                grams = parse_weight_grams(weight_text)
                result = format_eur_per_kilo(price_per_kilo(self.price, grams))
            except ValueError as exc:
                sublime.error_message("Kilohinta: %s" % exc)
                return
            self.view.run_command("insert", {"characters": result})

    class KilohintaCompareCommand(sublime_plugin.TextCommand):
        """Rank selected 'name; price; weight' lines by EUR/kg."""

        def run(self, edit):
            offers, errors = [], []
            for region in self.view.sel():
                for line in self.view.substr(region).splitlines():
                    if not line.strip():
                        continue
                    try:
                        offers.append(parse_offer_line(line))
                    except ValueError as exc:
                        errors.append(str(exc))
            if errors or not offers:
                sublime.error_message(
                    "Kilohinta: " + ("; ".join(errors) or "select offer lines first"))
                return
            rows = ["Kilohinta comparison (cheapest first):"]
            for name, price, grams, per_kilo in compare_offers(offers):
                rows.append("- %s: %s (%.2f EUR / %g g)" % (
                    name, format_eur_per_kilo(per_kilo), price, grams))
            self.view.run_command(
                "insert", {"characters": "\n" + "\n".join(rows) + "\n"})
