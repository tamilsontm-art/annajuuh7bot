
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from openai import AsyncOpenAI

logging.basicConfig(level=logging.INFO)

# Conexão com a inteligência artificial
ai = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])

# Histórico das conversas
historico = {}

# Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Olá! 👋 Sou sua assistente de inteligência artificial. "
        "Pode conversar comigo sobre qualquer assunto!"
    )

# Respostas da IA
async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuario = update.effective_user.id
    mensagem = update.message.text

    if usuario not in historico:
        historico[usuario] = []

    historico[usuario].append({
        "role": "user",
        "content": mensagem
    })

    try:
        resposta = await ai.responses.create(
            model="gpt-4.1-mini",
            instructions="Você é uma assistente virtual inteligente. "
                         "Responda em português, com clareza e simpatia.",
            input=historico[usuario][-20:]
        )

        texto = resposta.output_text

        historico[usuario].append({
            "role": "assistant",
            "content": texto
        })

        await update.message.reply_text(texto)

    except Exception:
        logging.exception("Erro na IA")
        await update.message.reply_text(
            "Ops! Tive um problema. Tente novamente daqui a pouco."
        )

# Inicialização
def main():
    app = Application.builder().token(
        os.environ["TELEGRAM_BOT_TOKEN"]
    ).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
    )

    app.run_polling()

if __name__ == "__main__":
    main()
