"""
Thin wrapper around Shopify's Admin REST API. When DEMO_MODE is true (default),
this returns nothing and the seeded local data is used instead — so the app
runs and looks fully alive without needing real Shopify credentials.

To go live: set DEMO_MODE=false and fill in SHOPIFY_SHOP_DOMAIN +
SHOPIFY_ADMIN_API_TOKEN in your .env (get these from a Shopify Partners dev
store: Settings > Apps and sales channels > Develop apps).
"""
import requests

from app.config import settings


class ShopifyClient:
    def __init__(self):
        self.shop = settings.shopify_shop_domain
        self.token = settings.shopify_admin_api_token
        self.base_url = f"https://{self.shop}/admin/api/2024-04"

    @property
    def is_configured(self) -> bool:
        return bool(self.shop and self.token) and not settings.demo_mode

    def _headers(self):
        return {"X-Shopify-Access-Token": self.token, "Content-Type": "application/json"}

    def fetch_recent_orders(self, since_iso: str | None = None):
        if not self.is_configured:
            return []
        params = {"status": "any", "limit": 250}
        if since_iso:
            params["created_at_min"] = since_iso
        resp = requests.get(f"{self.base_url}/orders.json", headers=self._headers(), params=params)
        resp.raise_for_status()
        return resp.json().get("orders", [])

    def fetch_inventory_levels(self):
        if not self.is_configured:
            return []
        resp = requests.get(f"{self.base_url}/products.json", headers=self._headers(), params={"limit": 250})
        resp.raise_for_status()
        return resp.json().get("products", [])


shopify_client = ShopifyClient()
