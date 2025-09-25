#!/usr/bin/env python
import json
import os
from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext
from PIL import Image, ImageDraw, ImageFont
import io
import asyncio

# Get bot token from environment
TOKEN = os.environ.get("YOUR_BOT_TOKEN")
if not TOKEN:
    raise ValueError("YOUR_BOT_TOKEN environment variable is required")

# Create application for webhook mode
application = Application.builder().token(TOKEN).build()

# Initialize application at module level
import asyncio
async def init_application():
    """Initialize the application for webhook mode"""
    if not application.initialized:
        await application.initialize()
        await application.start()

# Initialize on import
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

if not loop.is_running():
    loop.run_until_complete(init_application())

async def start(update: Update, context: CallbackContext) -> None:
    """Send a message when the command /start is issued."""
    user = update.effective_user
    if update.message and user:
        await update.message.reply_html(
            rf"Hi {user.mention_html()}! Welcome to the Vercel-deployed bot! 🚀",
        )

async def help_command(update: Update, context: CallbackContext) -> None:
    """Send a message when the command /help is issued."""
    if update.message:
        await update.message.reply_text(
            "This bot can create stylized images from your text messages!\n"
            "Just send me any text and I'll turn it into a beautiful image."
        )

async def stylize(update: Update, context: CallbackContext) -> None:
    """Create stylized image from user message"""
    if not update.message:
        return
    
    user_message = update.message.text
    if user_message is None:
        await update.message.reply_text("Please send a text message to stylize.")
        return

    try:
        # Create image
        img = Image.new('RGB', (600, 250), color=(73, 109, 137))
        d = ImageDraw.Draw(img)
        
        # Try to use a better font, fallback to default
        try:
            fnt = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 24)
        except:
            fnt = ImageFont.load_default()
        
        # Calculate text position (center it)
        text_bbox = d.textbbox((0, 0), user_message, font=fnt)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        x = (600 - text_width) // 2
        y = (250 - text_height) // 2
        
        # Draw text
        d.text((x, y), user_message, font=fnt, fill=(255, 255, 0))
        
        # Save to bytes buffer
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        # Send photo
        await update.message.reply_photo(photo=img_byte_arr)
        
    except Exception as e:
        await update.message.reply_text(f"Sorry, there was an error creating your image: {str(e)}")

# Register handlers
application.add_handler(CommandHandler("start", start))
application.add_handler(CommandHandler("help", help_command))
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, stylize))

async def process_update_async(update_data):
    """Process telegram update asynchronously"""
    try:
        # Create Update object
        update = Update.de_json(update_data, application.bot)
        
        # Process update with application
        await application.process_update(update)
        return True
    except Exception as e:
        print(f"Error processing update: {e}")
        return False

def handler(request):
    """Main Vercel handler function"""
    try:
        # Parse request method
        method = getattr(request, 'method', 'GET')
        
        if method == "GET":
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({
                    'status': 'Bot is running!',
                    'message': 'Webhook endpoint is ready'
                })
            }
        
        if method == "POST":
            # Get request body
            if hasattr(request, 'body'):
                body = request.body
            elif hasattr(request, 'data'):
                body = request.data
            else:
                body = request.get_data()
            
            # Decode if bytes
            if isinstance(body, bytes):
                body = body.decode('utf-8')
            
            # Parse JSON
            update_data = json.loads(body)
            
            # Run async processing
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            success = loop.run_until_complete(process_update_async(update_data))
            loop.close()
            
            if success:
                return {
                    'statusCode': 200,
                    'headers': {'Content-Type': 'application/json'},
                    'body': json.dumps({'status': 'ok'})
                }
            else:
                return {
                    'statusCode': 500,
                    'headers': {'Content-Type': 'application/json'},
                    'body': json.dumps({'error': 'Failed to process update'})
                }
    
    except Exception as e:
        print(f"Error processing request: {e}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': str(e)})
        }
    
    return {
        'statusCode': 405,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps({'error': 'Method not allowed'})
    }

# Export for Vercel
def main(request):
    return handler(request)