"""Message template rendering for re-engagement WhatsApp messages."""

DEFAULT_TEMPLATE = "Hi {name}, good news — {product} is back in stock! Reply to reserve yours."


def render_message(customer_name: str, product_name: str, template: str = DEFAULT_TEMPLATE) -> str:
    return template.format(name=customer_name, product=product_name)
