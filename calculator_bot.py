"""
StudyTime Portfolio Calculator Bot
----------------------------------
A small Telegram calculator bot suitable for a portfolio demo.

Setup:
1. Create a bot with @BotFather and copy its token.
2. Set the BOT_TOKEN environment variable (recommended), or paste the token
   into BOT_TOKEN below.
3. Install dependencies: pip install -r requirements.txt
4. Run: python calculator_bot.py

Supported operations: +  -  *  /  //  %  ** and parentheses.
The evaluator only accepts numeric constants and these arithmetic operators.
"""

import ast
import logging
import os
import operator
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# Prefer an environment variable so the secret token is not committed to Git.
BOT_TOKEN = os.getenv("BOT_TOKEN", "PASTE_YOUR_BOT_TOKEN_HERE")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_calculate(expression: str):
    """Evaluate a basic arithmetic expression without using eval()."""
    if len(expression) > 100:
        raise ValueError("عبارت خیلی طولانی است.")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        raise ValueError("عبارت ریاضی معتبر نیست.")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left = evaluate(node.left)
            right = evaluate(node.right)

            # Avoid unreasonable exponentiation and huge results.
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("توان بیش از حد بزرگ است.")

            result = OPERATORS[type(node.op)](left, right)
            if isinstance(result, (int, float)) and abs(result) > 10**100:
                raise ValueError("نتیجه بیش از حد بزرگ است.")
            return result

        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.operand))

        raise ValueError("فقط عملیات ریاضی ساده مجاز است.")

    try:
        result = evaluate(tree)
    except ZeroDivisionError:
        raise ValueError("تقسیم بر صفر امکان‌پذیر نیست.")
    except OverflowError:
        raise ValueError("عدد یا نتیجه بیش از حد بزرگ است.")

    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = (
        "سلام! 👋 به ربات ماشین‌حساب خوش اومدی.\n\n"
        "یک عبارت ریاضی بفرست تا محاسبه‌اش کنم.\n\n"
        "مثال‌ها:\n"
        "• 12 + 8\n"
        "• (25 * 4) / 2\n"
        "• 2 ** 5\n\n"
        "برای راهنما دستور /help رو بفرست."
    )
    await update.message.reply_text(welcome)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🧮 راهنمای ماشین‌حساب\n\n"
        "عملیات قابل پشتیبانی:\n"
        "+ جمع\n- تفریق\n* ضرب\n/ تقسیم\n"
        "// تقسیم صحیح\n% باقیمانده\n** توان\n"
        "() پرانتز\n\n"
        "مثال: (15 + 5) * 3\n"
        "برای شروع دوباره /start رو بفرست."
    )
    await update.message.reply_text(help_text)


async def calculate_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    expression = update.message.text.strip()

    try:
        result = safe_calculate(expression)
        await update.message.reply_text(f"نتیجه: {result}")
    except ValueError as error:
        await update.message.reply_text(
            f"❌ {error}\n\n"
            "مثلاً این عبارت رو امتحان کن:\n"
            " (10 + 5) * 2"
        )


def main():
    if BOT_TOKEN == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError(
            "توکن ربات تنظیم نشده است. BOT_TOKEN را در محیط تعریف کن "
            "یا آن را در ابتدای فایل قرار بده."
        )

    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, calculate_message)
    )

    logger.info("Calculator bot is running...")
    application.run_polling()


if __name__ == "__main__":
    main()
