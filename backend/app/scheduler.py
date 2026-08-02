from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.modules.inventory import service as inventory_service

scheduler = BackgroundScheduler()


def scheduled_forecast_job():
    db = SessionLocal()
    try:
        inventory_service.sync_shopify_data(db)
        inventory_service.run_forecast_for_all_products(db)
    finally:
        db.close()


def start_scheduler():
    # Every 6 hours in production; feel free to shorten this while demoing.
    scheduler.add_job(scheduled_forecast_job, "interval", hours=6, id="forecast_job", replace_existing=True)
    scheduler.start()
