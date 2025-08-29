from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .settings import settings
from .database import db
from . import auth, services, orders, deposits, admin

app = FastAPI(title="SGFOLLO API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

app.include_router(auth.router)
app.include_router(services.router)
app.include_router(orders.router)
app.include_router(deposits.router)
app.include_router(admin.router)

# Seed default services if empty
@app.on_event("startup")
async def seed_services():
    count = await db.services.count_documents({})
    if count > 0:
        return
    defaults = [
        # Instagram
        {"slug":"ig_followers","platform":"Instagram","name":"Instagram Followers","unit":"follower","price_per_unit_points":6,"fields":["username"]},
        {"slug":"ig_views","platform":"Instagram","name":"Instagram Views","unit":"10000 views","price_per_unit_points":5000,"fields":["link"],"min_qty":1,"max_qty":1000000},
        {"slug":"ig_likes","platform":"Instagram","name":"Instagram Likes","unit":"1500 likes","price_per_unit_points":1000,"fields":["link"],"min_qty":1,"max_qty":1000000},
        {"slug":"ig_comments","platform":"Instagram","name":"Instagram Comments","unit":"comment","price_per_unit_points":3,"fields":["link","comment"]},
        {"slug":"ig_story","platform":"Instagram","name":"Instagram Story Views","unit":"1000 views","price_per_unit_points":500,"fields":["link"]},
        # TikTok
        {"slug":"tt_followers","platform":"TikTok","name":"TikTok Followers","unit":"follower","price_per_unit_points":6,"fields":["username"]},
        {"slug":"tt_views","platform":"TikTok","name":"TikTok Views","unit":"10000 views","price_per_unit_points":5000,"fields":["link"]},
        {"slug":"tt_points","platform":"TikTok","name":"TikTok Points","unit":"point","price_per_unit_points":1,"fields":["username"]},
        # Telegram
        {"slug":"tg_members","platform":"Telegram","name":"Telegram Members","unit":"member","price_per_unit_points":4,"fields":["link"]},
        # YouTube
        {"slug":"yt_subs","platform":"YouTube","name":"YouTube Subscribers","unit":"subscriber","price_per_unit_points":8,"fields":["link"]},
        {"slug":"yt_views","platform":"YouTube","name":"YouTube Views","unit":"10000 views","price_per_unit_points":5000,"fields":["link"]},
        # Facebook
        {"slug":"fb_followers","platform":"Facebook","name":"Facebook Followers","unit":"follower","price_per_unit_points":6,"fields":["link"]},
        # Twitter/X
        {"slug":"tw_followers","platform":"Twitter","name":"Twitter Followers","unit":"follower","price_per_unit_points":6,"fields":["username"]},
        # Gaming
        {"slug":"pubg_uc","platform":"PUBG","name":"PUBG UC","unit":"UC","price_per_unit_points":1,"fields":["player_id"]},
        {"slug":"coc_gems","platform":"Clash of Clans","name":"Clash of Clans Gems","unit":"gem","price_per_unit_points":1,"fields":["player_tag"]},
        # Subscriptions
        {"slug":"netflix","platform":"Netflix","name":"Netflix Subscription","unit":"month","price_per_unit_points":10000,"fields":["email"]},
        {"slug":"shahid","platform":"Shahid","name":"Shahid Subscription","unit":"month","price_per_unit_points":8000,"fields":["email"]},
    ]
    for s in defaults:
        await db.services.update_one({"slug": s["slug"]}, {"$set": s}, upsert=True)