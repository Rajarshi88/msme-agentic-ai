from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    secret_key: str = "dev-secret-change-me"
    database_url: str = "postgresql://msme_user:msme_pass@db:5432/msme_db"
    demo_mode: bool = True

    shopify_shop_domain: str = ""
    shopify_admin_api_token: str = ""

    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_from: str = "whatsapp:+14155238886"

    owner_email: str = "owner@example.com"
    owner_password: str = "changeme123"

    access_token_expire_minutes: int = 60 * 24

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
