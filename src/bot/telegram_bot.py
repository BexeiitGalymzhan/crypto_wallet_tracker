from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters.command import CommandStart, Command
from datetime import datetime, timezone
from bot.queries import get_portfolio, get_bottom_movers, get_top_movers
from dotenv import load_dotenv
import os

load_dotenv()

bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher()


@dp.message(CommandStart())
async def send_welcome(message: Message):
    await message.answer("👋 Hey! I'm your crypto portfolio bot.\n\n"
                         "Commands:\n"
                         "/portfolio — view your current holdings\n"
                         "/report — daily market summary")


@dp.message(Command("portfolio"))
async def portfolio(message: Message):
    portfolio_data = get_portfolio()
    if not portfolio_data:
        await message.answer("Your portfolio is currently empty.")
        return

    total_value = sum(coin['CURRENT_VALUE_USD'] for coin in portfolio_data)
    total_pnl = sum(r["PNL_24H_USD"] for r in portfolio_data)
    pnl_emoji = "🟢" if total_pnl >= 0 else "🔴"

    wallet = []

    for r in portfolio_data:
        emoji = "🟢" if r["PRICE_CHANGE_PCT_24H"] >= 0 else "🔴"
        wallet.append(
            f"{emoji} {r['SYMBOL'].upper()}: {r['AMOUNT_HELD']} × "
            f"${r['CURRENT_PRICE']:,.2f} = ${r['CURRENT_VALUE_USD']:,.2f} "
            f"({r['PRICE_CHANGE_PCT_24H']:+.2f}%)"
        )

    formatted_wallet = "\n".join(wallet)

    await message.answer(f"💼 Portfolio — {datetime.now(timezone.utc).strftime('%b %d, %Y')}\n\n"
                         f"{formatted_wallet}\n"
                         f"\n{pnl_emoji} 24h PnL: ${total_pnl:+,.2f}"
                         f"\n💰 Total Value: ${total_value:,.2f}")


@dp.message(Command("report"))
async def report(message: Message):
    top_movers = get_top_movers()
    bottom_movers = get_bottom_movers()

    if not top_movers and bottom_movers:
        await message.answer("No market data available.")
        return

    top_gainers = []
    for r in top_movers[:3]:
        top_gainers.append(
            f"- {r["SYMBOL"].upper()}: {"+" if r["PRICE_CHANGE_PCT_24H"] > 0 else "-"}{r["PRICE_CHANGE_PCT_24H"]}"
        )

    formatted_gainers = "\n".join(top_gainers)

    top_losers = []
    for r in bottom_movers[:3]:
        top_losers.append(
            f"- {r["SYMBOL"].upper()}: {"+" if r["PRICE_CHANGE_PCT_24H"] > 0 else ""}{r["PRICE_CHANGE_PCT_24H"]}"
        )

    formatted_losers = "\n".join(top_losers)

    await message.answer(f"📊 Market Report — {datetime.now(timezone.utc).strftime('%b %d, %Y')}\n\n"
                         "Top Gainers:\n"
                         f"{formatted_gainers}\n\n"
                         "Top Losers:\n"
                         f"{formatted_losers}\n\n"
                         )


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        import asyncio
        asyncio.run(main())

    except KeyboardInterrupt:
        pass
