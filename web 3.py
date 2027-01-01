#!/usr/bin/env python3


from __future__ import annotations

import os
import ssl
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Dict, Any
import os
import requests
from flask import Flask, render_template_string, request, send_from_directory

from flask import send_from_directory


###############################################################################
# Configuration (hardcoded with fallback to .env)
###############################################################################

CONTACT_EMAIL = "shamecore@icloud.com"  # shown on the site; receives contact messages
SENDER_EMAIL = "contact@pixenik.art"  # mailbox the site sends from

# SMTP (PrivateEmail via Namecheap)
SMTP_USER = os.getenv("SMTP_USER", SENDER_EMAIL)
SMTP_PASS = os.getenv("SMTP_PASS", "")  # set on the server, never in code
SMTP_SERVER = os.getenv("SMTP_SERVER", "mail.privateemail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 465))

# Telegram Bot (optional but recommended)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# App settings
PORT = int(os.getenv("PORT", 8080))
LOG_FILE = Path(os.getenv("LOG_FILE", "visitors.log"))
GENERATED_DIR = Path(os.getenv("GENERATED_DIR", "/var/www/gen"))
APP_PORT = PORT  # Use unified port config
PHONE_DISPLAY = "+1 604 612 2404"
PHONE_TEL = "+16046122404"

app = Flask(__name__)
visited_ips: set[str] = set(LOG_FILE.read_text().split()) if LOG_FILE.exists() else set()

###############################################################################
# Helper functions
###############################################################################
@app.route("/test-email")
def test_email():
     try:
          send_email("Test User", "test@example.com", "This is a test email.")
          return "✅ Test email sent successfully!"
     except Exception as e:
          return f"❌ Failed to send email: {e}"
def telegram_send(text: str) -> None:
          if not (TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID):
                    return
          try:
                    requests.post(
                              f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                              data={"chat_id": TELEGRAM_CHAT_ID, "text": text},
                              timeout=5,
                    )
          except Exception as exc:  # noqa: BLE001
                    app.logger.warning("Telegram error: %s", exc)
     
     
def log_visit(ip: str) -> None:
          if ip in visited_ips:
                    return
          visited_ips.add(ip)
          LOG_FILE.parent.mkdir(exist_ok=True)
          LOG_FILE.write_text("\n".join(sorted(visited_ips)))
          telegram_send(f"📬 New visitor – {ip} – {datetime.now():%Y-%m-%d %H:%M:%S}")
     
     
def send_email(name: str, sender_email: str, message: str) -> None:
     if not SMTP_PASS:
          app.logger.warning("SMTP_PASS not set – email skipped")
          return
     
     # Main message to you
     msg_to_you = MIMEMultipart()
     msg_to_you["From"] = SENDER_EMAIL
     msg_to_you["To"] = CONTACT_EMAIL
     msg_to_you["Subject"] = f"📨 Contact from {name}"
     msg_to_you["Reply-To"] = sender_email  # this allows you to reply directly to user
     msg_body = f"""
     📬 New message from Pixenik contact form

     👤 Name: {name}
     📧 Email: {sender_email}

     📝 Message:
     {message}
     """
     msg_to_you.attach(MIMEText(msg_body.strip(), "plain"))
     
     # Optional auto-reply to user
     auto_reply = MIMEMultipart()
     auto_reply["From"] = SENDER_EMAIL
     auto_reply["To"] = sender_email
     auto_reply["Reply-To"] = CONTACT_EMAIL
     auto_reply["Subject"] = "Thanks for contacting Pixenik ✨"
     auto_body = f"""
Hi {name},

Thanks for reaching out to Pixenik! 👋

Your message has been received, and I’ll get back to you as soon as possible.

Here’s what you sent:
------------------------------
{message}
------------------------------

In the meantime, feel free to check out the latest AI art at https://pixenik.art/gallery

Warm regards,  
Gary Makinson  
shamecore@icloud.com
"""
     auto_reply.attach(MIMEText(auto_body.strip(), "plain"))
     
     try:
          with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=ssl.create_default_context()) as server:
               server.login(SMTP_USER, SMTP_PASS)
               server.send_message(msg_to_you)
               server.send_message(auto_reply)
     except Exception as exc:
          app.logger.warning("Email error: %s", exc)
          telegram_send(f"[Email error] {exc}")
###############################################################################
# UI snippets (CSS is inline)
###############################################################################
NAVBAR = """
<header class='site-header'>
     <div class='logo'><a href='/' aria-label='Pixenik home'>✨ Pixenik</a></div>
     <button class='nav-toggle' aria-expanded='false' aria-label='Toggle navigation' onclick='toggleNav(this)'>☰</button>
     <nav class='nav-links' id='site-nav'>
          <a href='/'>Home</a>
          <a href='/eula'>EULA</a>
          <a href='/privacy'>Privacy</a>
          <a href='https://pixenik.art/gallery' target='_blank' rel='noopener'>Gallery</a>
          <a href='/contact'>Contact</a>
          <a class='btn btn-download' href='https://apps.apple.com/ca/app/pixel-dreamer-ai/id6480178550' target='_blank' rel='noopener'>📲 Download</a>
          <button class='btn btn-theme' onclick='toggleMode()'>🌙 Theme</button>
     </nav>
</header>
"""

PHONE_DISPLAY = "+1 604 612 2404"
PHONE_TEL = "+16046122404"

FOOTER = f"""
<footer class='site-footer'>
     <div class='inner'>
          <p class='name'>Gary Makinson</p>
          <p class='tagline'>“Crafting AI experiences that empower creators and inspire the future.”</p>
          <ul class='links'>
               <li>📧 Email: <a href='mailto:{CONTACT_EMAIL}'>{CONTACT_EMAIL}</a></li>
               <li>📞 Phone: <a href='tel:{PHONE_TEL}'>{PHONE_DISPLAY}</a></li>
               <li>🔗 <a href='https://linkedin.com/in/gary-makinson-b857b160' target='_blank' rel='noopener'>LinkedIn</a></li>
               <li>📲 <a href='https://apps.apple.com/ca/app/pixel-dreamer-ai/id6480178550' target='_blank' rel='noopener'>App Store</a></li>
               <li>☕ <a href='https://buymeacoffee.com/garymakinson' target='_blank' rel='noopener'>Buy Me a Coffee</a></li>
          </ul>
          <p style='margin-top:1rem;font-style:italic;color:#bbb;'>📩 Please wait after sending — you should receive a reply shortly at your email address.</p>
          <p style='margin-top:1rem;color:#888;font-size:0.9rem'>&copy; 2025 Pixenik • All rights reserved</p>
     </div>
</footer>
"""

###############################################################################
# Base template (styles + scripts)
###############################################################################
BASE_TEMPLATE = """d
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PixelDreamer Pro - Complete AI Art Platform with API</title>
<meta name="description" content="PixelDreamer Pro - AI Art App with Developer API. Download mobile app, purchase API keys, view terms & privacy policy. Complete AI art solution.">

<script src="https://cdn.tailwindcss.com"></script>
<script>
tailwind.config = {
  theme: {
    extend: {
      animation: {
        'fade-in': 'fadeIn 0.8s ease-out',
        'slide-up': 'slideUp 0.6s ease-out',
        'gentle-pulse': 'gentlePulse 3s ease-in-out infinite',
        'phone-float': 'phoneFloat 6s ease-in-out infinite',
        'app-bounce': 'appBounce 2s ease-in-out infinite'
      }
    }
  }
}
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Playfair+Display:wght@400;500;600;700;800&display=swap');

:root {
  --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --accent-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
      --app-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        --premium-gradient: linear-gradient(135deg, #ffd89b 0%, #19547b 100%);
          }
          
          body { font-family: 'Inter', sans-serif; scroll-behavior: smooth; }
          .font-display { font-family: 'Playfair Display', serif; }
          
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
          }
          
          @keyframes slideUp {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
          }
          
          @keyframes gentlePulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.8; }
          }
          
          @keyframes phoneFloat {
            0%, 100% { transform: translateY(0px) rotate(-2deg); }
            50% { transform: translateY(-20px) rotate(2deg); }
          }
          
          @keyframes appBounce {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
          }
          
          .glass-card {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
          }
          
          .glass-card:hover {
            background: rgba(255, 255, 255, 0.08);
            border-color: rgba(255, 255, 255, 0.2);
            transform: translateY(-5px);
          }
          
          .gradient-text {
            background: var(--app-gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
          }
          
          .app-button {
            background: var(--app-gradient);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
          }
          
          .app-button:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 35px rgba(102, 126, 234, 0.4);
          }
          
          .premium-button {
            background: var(--premium-gradient);
            position: relative;
            overflow: hidden;
          }
          
          .phone-mockup {
            background: linear-gradient(145deg, #1f2937, #111827);
              border: 8px solid #374151;
              border-radius: 3rem;
              position: relative;
              overflow: hidden;
              }
              
              .phone-mockup::before {
                content: '';
                position: absolute;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                width: 60px;
                height: 6px;
                background: #4b5563;
                border-radius: 3px;
                z-index: 10;
              }
              
              .modal {
                display: none;
                position: fixed;
                z-index: 1000;
                left: 0;
                top: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0,0,0,0.8);
                backdrop-filter: blur(5px);
              }
              
              .modal-content {
                background: linear-gradient(145deg, #1f2937, #111827);
                  margin: 2% auto;
                  padding: 0;
                  border-radius: 1rem;
                  width: 90%;
                  max-width: 800px;
                  max-height: 90vh;
                  overflow-y: auto;
                  border: 1px solid rgba(255, 255, 255, 0.1);
                  }
                  
                  .api-key-display {
                    background: #0f172a;
                    border: 2px solid #334155;
                    border-radius: 0.5rem;
                    padding: 1rem;
                    font-family: 'Courier New', monospace;
                    word-break: break-all;
                  }
                  
                  .pricing-card {
                    transition: all 0.3s ease;
                    position: relative;
                  }
                  
                  .pricing-card:hover {
                    transform: translateY(-10px);
                  }
                  
                  .pricing-card.popular {
                    border: 2px solid #f59e0b;
                    position: relative;
                  }
                  
                  .pricing-card.popular::before {
                    content: 'MOST POPULAR';
                    position: absolute;
                    top: -12px;
                    left: 50%;
                    transform: translateX(-50%);
                    background: linear-gradient(135deg, #f59e0b, #d97706);
                      color: white;
                      padding: 4px 16px;
                      border-radius: 12px;
                      font-size: 12px;
                      font-weight: bold;
                      }
                      </style>
                      </head>
                      <body class="bg-gray-900 text-white">
                      <!-- Navigation -->
                      <nav class="fixed w-full z-50 transition-all duration-300" id="navbar">
                      <div class="glass-card mx-4 mt-4 rounded-xl">
                      <div class="max-w-6xl mx-auto px-6 py-4">
                      <div class="flex justify-between items-center">
                      <div class="flex items-center space-x-3">
                      <div class="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-500 rounded-xl flex items-center justify-center animate-app-bounce">
                      <svg class="w-7 h-7 text-white" fill="currentColor" viewBox="0 0 24 24">
                      <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                      </svg>
                      </div>
                      <div>
                      <div class="gradient-text text-xl font-bold font-display">PixelDreamer</div>
                      <div class="text-xs text-gray-400">AI Art Platform</div>
                      </div>
                      </div>
                      
                      <div class="hidden lg:flex space-x-8">
                      <a href="#app-features" class="text-gray-300 hover:text-white transition-colors font-medium">App</a>
                      <a href="#api-section" class="text-gray-300 hover:text-white transition-colors font-medium">API</a>
                      <a href="#pricing" class="text-gray-300 hover:text-white transition-colors font-medium">Pricing</a>
                      <a href="#legal" class="text-gray-300 hover:text-white transition-colors font-medium">Legal</a>
                      <a href="#contact" class="text-gray-300 hover:text-white transition-colors font-medium">Contact</a>
                      </div>
                      
                      <div class="flex space-x-3">
                      <button class="premium-button px-4 py-2 rounded-lg font-medium text-white" onclick="openModal('apiModal')">
                      🔑 Get API Key
                      </button>
                      <button class="app-button px-4 py-2 rounded-lg font-medium text-white" onclick="downloadApp()">
                      📱 Get App
                      </button>
                      </div>
                      </div>
                      </div>
                      </div>
                      </nav>
                      
                      <!-- Hero Section -->
                      <section class="min-h-screen flex items-center pt-32 pb-16">
                      <div class="max-w-6xl mx-auto px-6">
                      <div class="grid lg:grid-cols-2 gap-16 items-center">
                      <div class="space-y-8 animate-fade-in">
                      <div class="inline-flex items-center glass-card px-4 py-2 rounded-full">
                      <div class="flex text-yellow-400 mr-3">
                      <span>★★★★★</span>
                      </div>
                      <span class="text-sm text-gray-300">#1 AI Art Platform • App + API • 10M+ Users</span>
                      </div>
                      
                      <h1 class="text-5xl lg:text-6xl font-bold leading-tight font-display">
                      AI Art Platform
                      <span class="gradient-text">Complete Solution</span>
                      </h1>
                      
                      <p class="text-xl text-gray-300 max-w-lg">
                      Mobile app for creators, powerful API for developers.
                        The complete AI art ecosystem with enterprise-grade reliability.
                        </p>
                        
                        <div class="flex flex-col sm:flex-row gap-4">
                        <button class="app-button px-8 py-4 rounded-xl font-semibold text-lg" onclick="downloadApp()">
                        📱 Download App
                        </button>
                        <button class="premium-button px-8 py-4 rounded-xl font-semibold text-lg" onclick="openModal('apiModal')">
                        🔑 Get API Access
                        </button>
                        </div>
                        
                        <div class="grid grid-cols-3 gap-6 pt-8">
                        <div class="text-center">
                        <div class="gradient-text text-2xl font-bold">10M+</div>
                        <div class="text-gray-400 text-sm">App Downloads</div>
                        </div>
                        <div class="text-center">
                        <div class="gradient-text text-2xl font-bold">50K+</div>
                        <div class="text-gray-400 text-sm">API Developers</div>
                        </div>
                        <div class="text-center">
                        <div class="gradient-text text-2xl font-bold">99.9%</div>
                        <div class="text-gray-400 text-sm">API Uptime</div>
                        </div>
                        </div>
                        </div>
                        
                        <div class="flex justify-center animate-slide-up">
                        <div class="phone-mockup w-80 h-[600px] animate-phone-float">
                        <div class="w-full h-full bg-gradient-to-br from-gray-800 to-gray-900 rounded-[2.5rem] relative overflow-hidden p-6">
                        <div class="flex justify-between items-center text-white text-sm mb-6 mt-4">
                        <div class="flex items-center space-x-1">
                        <div class="w-1 h-1 bg-white rounded-full"></div>
                        <div class="w-1 h-1 bg-white rounded-full"></div>
                        <div class="w-1 h-1 bg-white rounded-full"></div>
                        <span class="ml-2 text-xs">PixelDreamer</span>
                        </div>
                        <div class="flex items-center space-x-1">
                        <span class="text-xs">100%</span>
                        <div class="w-6 h-3 border border-white rounded-sm">
                        <div class="w-full h-full bg-green-400 rounded-sm"></div>
                        </div>
                        </div>
                        </div>
                        
                        <div class="space-y-4">
                        <div class="text-center mb-6">
                        <div class="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-500 rounded-2xl flex items-center justify-center mx-auto mb-3 animate-app-bounce">
                        <svg class="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                        </svg>
                        </div>
                        <h3 class="gradient-text text-lg font-semibold mb-1">AI Art Studio</h3>
                        <p class="text-gray-400 text-xs">Create • Edit • Share</p>
                        </div>
                        
                        <div class="grid grid-cols-2 gap-3">
                        <div class="aspect-square bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
                        <div class="text-center">
                        <div class="text-2xl mb-1">🎨</div>
                        <div class="text-white text-xs font-medium">Digital Art</div>
                        </div>
                        </div>
                        <div class="aspect-square bg-gradient-to-br from-green-500 to-teal-600 rounded-xl flex items-center justify-center">
                        <div class="text-center">
                        <div class="text-2xl mb-1">👤</div>
                        <div class="text-white text-xs font-medium">Portraits</div>
                        </div>
                        </div>
                        <div class="aspect-square bg-gradient-to-br from-orange-500 to-red-600 rounded-xl flex items-center justify-center">
                        <div class="text-center">
                        <div class="text-2xl mb-1">🏔️</div>
                        <div class="text-white text-xs font-medium">Landscapes</div>
                        </div>
                        </div>
                        <div class="aspect-square bg-gradient-to-br from-purple-500 to-pink-600 rounded-xl flex items-center justify-center">
                        <div class="text-center">
                        <div class="text-2xl mb-1">✨</div>
                        <div class="text-white text-xs font-medium">Abstract</div>
                        </div>
                        </div>
                        </div>
                        
                        <div class="space-y-3 mt-6">
                        <button class="app-button w-full py-3 rounded-xl text-sm font-semibold">
                        🎨 Create New Artwork
                        </button>
                        <div class="flex space-x-2">
                        <button class="flex-1 border border-gray-600 py-2 rounded-lg text-xs font-medium hover:border-gray-400 transition-colors">Gallery</button>
                        <button class="flex-1 border border-gray-600 py-2 rounded-lg text-xs font-medium hover:border-gray-400 transition-colors">Share</button>
                        </div>
                        </div>
                        </div>
                        </div>
                        </div>
                        </div>
                        </div>
                        </div>
                        </section>
                        
                        <!-- API Section -->
                        <section id="api-section" class="py-20 bg-gray-800/30">
                        <div class="max-w-6xl mx-auto px-6">
                        <div class="text-center mb-16">
                        <div class="inline-block glass-card px-4 py-2 rounded-full mb-6">
                        <span class="gradient-text font-semibold text-sm">🔑 DEVELOPER API</span>
                        </div>
                        <h2 class="text-4xl lg:text-5xl font-bold font-display mb-6">
                        Powerful <span class="gradient-text">AI Art API</span>
                        </h2>
                        <p class="text-xl text-gray-300 max-w-3xl mx-auto">
                        Integrate AI art generation into your applications with our enterprise-grade API.
                        Reliable, fast, and scalable for any project size.
                          </p>
                          </div>
                          
                          <div class="grid lg:grid-cols-2 gap-12 items-center">
                          <div class="space-y-8">
                          <div class="glass-card p-6 rounded-xl">
                          <h3 class="text-xl font-bold mb-4">🚀 Quick Integration</h3>
                          <p class="text-gray-300 mb-4">Get started in minutes with our simple REST API</p>
                          <div class="bg-gray-900 rounded-lg p-4 text-sm font-mono text-green-400">
                          <div class="text-gray-500"># Simple API call</div>
                          <div>curl -X POST https://api.pixeldreamer.com/generate \</div>
                          <div>&nbsp;&nbsp;-H "Authorization: Bearer YOUR_API_KEY" \</div>
                          <div>&nbsp;&nbsp;-d '{"prompt": "A beautiful sunset"}'</div>
                          </div>
                          </div>
                          
                          <div class="glass-card p-6 rounded-xl">
                          <h3 class="text-xl font-bold mb-4">⚡ Lightning Fast</h3>
                          <p class="text-gray-300 mb-4">Generate high-quality images in under 3 seconds</p>
                          <div class="grid grid-cols-2 gap-4">
                          <div class="text-center">
                          <div class="gradient-text text-2xl font-bold">2.8s</div>
                          <div class="text-gray-400 text-sm">Avg Response</div>
                          </div>
                          <div class="text-center">
                          <div class="gradient-text text-2xl font-bold">99.9%</div>
                          <div class="text-gray-400 text-sm">Uptime SLA</div>
                          </div>
                          </div>
                          </div>
                          
                          <div class="glass-card p-6 rounded-xl">
                          <h3 class="text-xl font-bold mb-4">🔒 Enterprise Security</h3>
                          <p class="text-gray-300 mb-4">SOC 2 compliant with advanced security features</p>
                          <ul class="space-y-2 text-sm text-gray-400">
                          <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>API key authentication</li>
                          <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Rate limiting & monitoring</li>
                          <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>HTTPS encryption</li>
                          </ul>
                          </div>
                          </div>
                          
                          <div class="glass-card p-8 rounded-2xl">
                          <h3 class="text-2xl font-bold font-display mb-6">Try the API Live</h3>
                          <div class="space-y-6">
                          <div>
                          <label class="block text-sm font-medium text-gray-300 mb-2">API Endpoint</label>
                          <div class="bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-green-400 font-mono text-sm">
                          POST /api/v1/generate
                          </div>
                          </div>
                          
                          <div>
                          <label class="block text-sm font-medium text-gray-300 mb-2">Your Prompt</label>
                          <input
                          type="text"
                          placeholder="A magical forest with glowing trees..."
                          class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none transition-colors"
                          id="apiPrompt"
                          >
                          </div>
                          
                          <div>
                          <label class="block text-sm font-medium text-gray-300 mb-2">Style</label>
                          <select class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white focus:border-purple-500 focus:outline-none transition-colors" id="apiStyle">
                          <option>realistic</option>
                          <option>artistic</option>
                          <option>cartoon</option>
                          <option>abstract</option>
                          </select>
                          </div>
                          
                          <button class="app-button w-full py-3 rounded-lg font-semibold" onclick="testAPI()">
                          🚀 Test API Call
                          </button>
                          
                          <div id="apiResponse" class="hidden">
                          <label class="block text-sm font-medium text-gray-300 mb-2">API Response</label>
                          <div class="bg-gray-900 border border-gray-600 rounded-lg p-4 text-sm font-mono text-green-400 max-h-40 overflow-y-auto">
                          <div id="apiResponseContent"></div>
                          </div>
                          </div>
                          </div>
                          </div>
                          </div>
                          </div>
                          </section>
                          
                          <!-- Pricing Section -->
                          <section id="pricing" class="py-20">
                          <div class="max-w-6xl mx-auto px-6">
                          <div class="text-center mb-16">
                          <div class="inline-block glass-card px-4 py-2 rounded-full mb-6">
                          <span class="gradient-text font-semibold text-sm">💰 API PRICING</span>
                          </div>
                          <h2 class="text-4xl lg:text-5xl font-bold font-display mb-6">
                          Simple <span class="gradient-text">Transparent Pricing</span>
                          </h2>
                          <p class="text-xl text-gray-300 max-w-3xl mx-auto">
                          Choose the perfect plan for your needs. All plans include full API access,
                            documentation, and 24/7 support.
                            </p>
                            </div>
                            
                            <div class="grid lg:grid-cols-3 gap-8">
                            <!-- Starter Plan -->
                            <div class="pricing-card glass-card p-8 rounded-2xl">
                            <div class="text-center mb-8">
                            <h3 class="text-2xl font-bold font-display mb-2">Starter</h3>
                            <p class="text-gray-400 mb-6">Perfect for testing and small projects</p>
                              <div class="mb-6">
                              <span class="text-4xl font-bold gradient-text">$29</span>
                              <span class="text-gray-400">/month</span>
                              </div>
                              <button class="app-button w-full py-3 rounded-lg font-semibold" onclick="purchaseAPI('starter')">
                              Get Started
                              </button>
                              </div>
                              
                              <ul class="space-y-3 text-sm">
                              <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>1,000 API calls/month</li>
                              <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Standard resolution (512x512)</li>
                              <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Email support</li>
                              <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>API documentation</li>
                              <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Basic rate limiting</li>
                              </ul>
                              </div>
                              
                              <!-- Professional Plan -->
                              <div class="pricing-card popular glass-card p-8 rounded-2xl">
                              <div class="text-center mb-8">
                              <h3 class="text-2xl font-bold font-display mb-2">Professional</h3>
                              <p class="text-gray-400 mb-6">Best for growing businesses</p>
                                <div class="mb-6">
                                <span class="text-4xl font-bold gradient-text">$99</span>
                                <span class="text-gray-400">/month</span>
                                </div>
                                <button class="premium-button w-full py-3 rounded-lg font-semibold text-white" onclick="purchaseAPI('professional')">
                                Get Professional
                                </button>
                                </div>
                                
                                <ul class="space-y-3 text-sm">
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>10,000 API calls/month</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>HD resolution (1024x1024)</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Priority support</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Advanced features</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Higher rate limits</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Usage analytics</li>
                                </ul>
                                </div>
                                
                                <!-- Enterprise Plan -->
                                <div class="pricing-card glass-card p-8 rounded-2xl">
                                <div class="text-center mb-8">
                                <h3 class="text-2xl font-bold font-display mb-2">Enterprise</h3>
                                <p class="text-gray-400 mb-6">For large-scale applications</p>
                                <div class="mb-6">
                                <span class="text-4xl font-bold gradient-text">$499</span>
                                <span class="text-gray-400">/month</span>
                                </div>
                                <button class="app-button w-full py-3 rounded-lg font-semibold" onclick="purchaseAPI('enterprise')">
                                Contact Sales
                                </button>
                                </div>
                                
                                <ul class="space-y-3 text-sm">
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>100,000 API calls/month</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Ultra HD (2048x2048)</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>24/7 phone support</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Custom integrations</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>Dedicated account manager</li>
                                <li class="flex items-center"><span class="w-1.5 h-1.5 bg-green-400 rounded-full mr-3"></span>SLA guarantee</li>
                                </ul>
                                </div>
                                </div>
                                </div>
                                </section>
                                
                                <!-- Legal Section -->
                                <section id="legal" class="py-20 bg-gray-800/30">
                                <div class="max-w-6xl mx-auto px-6">
                                <div class="text-center mb-16">
                                <div class="inline-block glass-card px-4 py-2 rounded-full mb-6">
                                <span class="gradient-text font-semibold text-sm">📋 LEGAL & COMPLIANCE</span>
                                </div>
                                <h2 class="text-4xl lg:text-5xl font-bold font-display mb-6">
                                Legal <span class="gradient-text">Documentation</span>
                                </h2>
                                <p class="text-xl text-gray-300 max-w-3xl mx-auto">
                                Complete legal framework ensuring compliance and protecting both users and developers.
                                </p>
                                </div>
                                
                                <div class="grid lg:grid-cols-3 gap-8">
                                <div class="glass-card p-6 rounded-xl cursor-pointer" onclick="openModal('privacyModal')">
                                <div class="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center mb-6">
                                <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-9a2 2 0 00-2-2H6a2 2 0 00-2 2v9a2 2 0 002 2zm10-12V6a4 4 0 00-8 0v3h8z"/>
                                </svg>
                                </div>
                                <h3 class="text-xl font-bold mb-4">Privacy Policy</h3>
                                <p class="text-gray-300 mb-4">How we collect, use, and protect your personal information and data.</p>
                                <div class="text-purple-400 font-medium">Read Privacy Policy →</div>
                                </div>
                                
                                <div class="glass-card p-6 rounded-xl cursor-pointer" onclick="openModal('termsModal')">
                                <div class="w-16 h-16 bg-gradient-to-br from-green-500 to-teal-600 rounded-2xl flex items-center justify-center mb-6">
                                <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                                </svg>
                                </div>
                                <h3 class="text-xl font-bold mb-4">Terms of Service</h3>
                                <p class="text-gray-300 mb-4">Terms and conditions for using our platform, app, and API services.</p>
                                  <div class="text-purple-400 font-medium">Read Terms →</div>
                                  </div>
                                  
                                  <div class="glass-card p-6 rounded-xl cursor-pointer" onclick="openModal('eulaModal')">
                                  <div class="w-16 h-16 bg-gradient-to-br from-orange-500 to-red-600 rounded-2xl flex items-center justify-center mb-6">
                                  <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V8a2 2 0 00-2-2h-5m-4 0V5a2 2 0 114 0v1m-4 0a2 2 0 104 0m-5 8a2 2 0 100-4 2 2 0 000 4zm0 0c1.306 0 2.417.835 2.83 2M9 14a3.001 3.001 0 00-2.83 2M15 11h3m-3 4h2"/>
                                  </svg>
                                  </div>
                                  <h3 class="text-xl font-bold mb-4">EULA</h3>
                                  <p class="text-gray-300 mb-4">End User License Agreement for our mobile application and software.</p>
                                    <div class="text-purple-400 font-medium">Read EULA →</div>
                                    </div>
                                    </div>
                                    </div>
                                    </section>
                                    
                                    <!-- Contact Section -->
                                    <section id="contact" class="py-20">
                                    <div class="max-w-6xl mx-auto px-6">
                                    <div class="text-center mb-16">
                                    <div class="inline-block glass-card px-4 py-2 rounded-full mb-6">
                                    <span class="gradient-text font-semibold text-sm">📞 CONTACT US</span>
                                    </div>
                                    <h2 class="text-4xl lg:text-5xl font-bold font-display mb-6">
                                    Get in <span class="gradient-text">Touch</span>
                                    </h2>
                                    <p class="text-xl text-gray-300 max-w-3xl mx-auto">
                                    Questions about our platform? Need technical support? Want to discuss enterprise solutions?
                                    </p>
                                    </div>
                                    
                                    <div class="grid lg:grid-cols-2 gap-12">
                                    <div class="glass-card p-8 rounded-2xl">
                                    <h3 class="text-2xl font-bold font-display mb-6">Send us a Message</h3>
                                    <form class="space-y-6" onsubmit="submitContactForm(event)">
                                    <div class="grid md:grid-cols-2 gap-4">
                                    <div>
                                    <label class="block text-sm font-medium text-gray-300 mb-2">First Name</label>
                                    <input type="text" required class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none transition-colors" placeholder="John">
                                    </div>
                                    <div>
                                    <label class="block text-sm font-medium text-gray-300 mb-2">Last Name</label>
                                    <input type="text" required class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none transition-colors" placeholder="Doe">
                                    </div>
                                    </div>
                                    
                                    <div>
                                    <label class="block text-sm font-medium text-gray-300 mb-2">Email Address</label>
                                    <input type="email" required class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none transition-colors" placeholder="john@example.com">
                                    </div>
                                    
                                    <div>
                                    <label class="block text-sm font-medium text-gray-300 mb-2">Subject</label>
                                    <select class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white focus:border-purple-500 focus:outline-none transition-colors">
                                    <option>App Support</option>
                                    <option>API Technical Support</option>
                                    <option>Billing Question</option>
                                    <option>Enterprise Sales</option>
                                    <option>Partnership Inquiry</option>
                                    <option>Other</option>
                                    </select>
                                    </div>
                                    
                                    <div>
                                    <label class="block text-sm font-medium text-gray-300 mb-2">Message</label>
                                    <textarea rows="5" required class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none transition-colors resize-none" placeholder="Tell us how we can help you..."></textarea>
                                    </div>
                                    
                                    <button type="submit" class="app-button w-full py-3 rounded-lg font-semibold">
                                    📧 Send Message
                                    </button>
                                    </form>
                                    </div>
                                    
                                    <div class="space-y-8">
                                    <div class="glass-card p-6 rounded-xl">
                                    <h4 class="font-semibold text-white mb-4">🏢 Business Information</h4>
                                    <div class="space-y-3 text-gray-300">
                                    <div>PixelDreamer Technologies Inc.</div>
                                    <div>123 Innovation Drive, Suite 100</div>
                                    <div>San Francisco, CA 94105</div>
                                    <div>United States</div>
                                    </div>
                                    </div>
                                    
                                    <div class="glass-card p-6 rounded-xl">
                                    <h4 class="font-semibold text-white mb-4">📞 Support Channels</h4>
                                    <div class="space-y-3">
                                    <div class="flex items-center text-gray-300">
                                    <span class="w-2 h-2 bg-green-400 rounded-full mr-3"></span>
                                    Email: support@pixeldreamer.com
                                    </div>
                                    <div class="flex items-center text-gray-300">
                                    <span class="w-2 h-2 bg-green-400 rounded-full mr-3"></span>
                                    API Support: api@pixeldreamer.com
                                    </div>
                                    <div class="flex items-center text-gray-300">
                                    <span class="w-2 h-2 bg-green-400 rounded-full mr-3"></span>
                                    Sales: sales@pixeldreamer.com
                                    </div>
                                    </div>
                                    </div>
                                    
                                    <div class="glass-card p-6 rounded-xl">
                                    <h4 class="font-semibold text-white mb-4">🕒 Support Hours</h4>
                                    <div class="space-y-2 text-gray-300 text-sm">
                                    <div>Monday - Friday: 9:00 AM - 6:00 PM PST</div>
                                    <div>Saturday: 10:00 AM - 4:00 PM PST</div>
                                    <div>Sunday: Closed</div>
                                    <div class="text-green-400 font-medium mt-3">Enterprise: 24/7 Support Available</div>
                                    </div>
                                    </div>
                                    </div>
                                    </div>
                                    </div>
                                    </section>
                                    
                                    <!-- Footer -->
                                    <footer class="py-16 border-t border-gray-800">
                                    <div class="max-w-6xl mx-auto px-6">
                                    <div class="grid lg:grid-cols-4 gap-8 mb-12">
                                    <div class="lg:col-span-2">
                                    <div class="flex items-center space-x-3 mb-6">
                                    <div class="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
                                    <svg class="w-7 h-7 text-white" fill="currentColor" viewBox="0 0 24 24">
                                    <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                                    </svg>
                                    </div>
                                    <div>
                                    <div class="gradient-text text-xl font-bold font-display">PixelDreamer</div>
                                    <div class="text-gray-400 text-sm">Complete AI Art Platform</div>
                                    </div>
                                    </div>
                                    <p class="text-gray-300 max-w-md mb-6">
                                    The world's most comprehensive AI art platform. Mobile app for creators,
            powerful API for developers, enterprise solutions for businesses.
          </p>
        </div>
        
        <div>
          <h4 class="font-semibold text-white mb-4">Platform</h4>
          <ul class="space-y-3 text-gray-400">
            <li><a href="#app-features" class="hover:text-white transition-colors">Mobile App</a></li>
            <li><a href="#api-section" class="hover:text-white transition-colors">Developer API</a></li>
            <li><a href="#pricing" class="hover:text-white transition-colors">Pricing</a></li>
            <li><a href="#" class="hover:text-white transition-colors">Documentation</a></li>
          </ul>
        </div>
        
        <div>
          <h4 class="font-semibold text-white mb-4">Legal</h4>
          <ul class="space-y-3 text-gray-400">
            <li><a href="#" class="hover:text-white transition-colors" onclick="openModal('privacyModal')">Privacy Policy</a></li>
            <li><a href="#" class="hover:text-white transition-colors" onclick="openModal('termsModal')">Terms of Service</a></li>
            <li><a href="#" class="hover:text-white transition-colors" onclick="openModal('eulaModal')">EULA</a></li>
            <li><a href="#contact" class="hover:text-white transition-colors">Contact</a></li>
          </ul>
        </div>
      </div>
      
      <div class="border-t border-gray-800 pt-8 flex flex-col lg:flex-row justify-between items-center">
        <p class="text-gray-400 mb-4 lg:mb-0">
          &copy; 2024 PixelDreamer Technologies Inc. All rights reserved.
        </p>
        <div class="flex items-center space-x-4">
          <div class="text-gray-400 text-sm">SOC 2 Compliant • GDPR Ready</div>
        </div>
      </div>
    </div>
  </footer>

  <!-- Modals -->
  
  <!-- API Key Purchase Modal -->
  <div id="apiModal" class="modal">
    <div class="modal-content">
      <div class="p-8">
        <div class="flex justify-between items-center mb-6">
          <h2 class="text-2xl font-bold font-display">Get Your API Key</h2>
          <button class="text-gray-400 hover:text-white text-2xl" onclick="closeModal('apiModal')">&times;</button>
        </div>
        
        <div class="space-y-6">
          <div class="glass-card p-6 rounded-xl">
            <h3 class="text-lg font-semibold mb-4">🔑 Instant API Key Generation</h3>
            <p class="text-gray-300 mb-4">Get your API key instantly and start integrating AI art generation into your applications.</p>
            
            <form onsubmit="generateAPIKey(event)" class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Email Address</label>
                <input type="email" required class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-purple-500 focus:outline-none transition-colors" placeholder="your@email.com">
              </div>
              
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Plan Selection</label>
                <select class="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-white focus:border-purple-500 focus:outline-none transition-colors" id="planSelect">
                  <option value="starter">Starter - $29/month</option>
                  <option value="professional">Professional - $99/month</option>
                  <option value="enterprise">Enterprise - $499/month</option>
                </select>
              </div>
              
              <button type="submit" class="premium-button w-full py-3 rounded-lg font-semibold text-white">
                🔑 Generate API Key & Purchase
              </button>
            </form>
          </div>
          
          <div id="apiKeyResult" class="hidden">
            <div class="glass-card p-6 rounded-xl">
              <h3 class="text-lg font-semibold mb-4 text-green-400">✅ API Key Generated Successfully!</h3>
              <div class="space-y-4">
                <div>
                  <label class="block text-sm font-medium text-gray-300 mb-2">Your API Key</label>
                  <div class="api-key-display" id="generatedAPIKey">
                    pk_live_1234567890abcdef1234567890abcdef1234567890abcdef
                  </div>
                  <button class="mt-2 text-purple-400 hover:text-purple-300 text-sm" onclick="copyAPIKey()">
                    📋 Copy to Clipboard
                  </button>
                </div>
                
                <div class="bg-yellow-900/20 border border-yellow-600 rounded-lg p-4">
                  <div class="flex items-center mb-2">
                    <span class="text-yellow-400 mr-2">⚠️</span>
                    <span class="font-semibold text-yellow-400">Important Security Notice</span>
                  </div>
                  <p class="text-yellow-200 text-sm">
                    Store this API key securely. It will only be shown once.
                    Never share it publicly or commit it to version control.
                  </p>
                </div>
                
                <div class="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <div class="text-gray-400">Plan</div>
                    <div class="font-semibold" id="selectedPlan">Professional</div>
                  </div>
                  <div>
                    <div class="text-gray-400">Monthly Limit</div>
                    <div class="font-semibold" id="monthlyLimit">10,000 calls</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Privacy Policy Modal -->
  <div id="privacyModal" class="modal">
    <div class="modal-content">
      <div class="p-8">
        <div class="flex justify-between items-center mb-6">
          <h2 class="text-2xl font-bold font-display">Privacy Policy</h2>
          <button class="text-gray-400 hover:text-white text-2xl" onclick="closeModal('privacyModal')">&times;</button>
        </div>
        
        <div class="space-y-6 text-gray-300 max-h-96 overflow-y-auto">
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">1. Information We Collect</h3>
            <p class="mb-4">We collect information you provide directly to us, such as when you create an account, use our services, or contact us for support.</p>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Account information (email, username, profile data)</li>
              <li>Usage data (API calls, app interactions, generated content)</li>
              <li>Device information (IP address, browser type, operating system)</li>
              <li>Payment information (processed securely through third-party providers)</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">2. How We Use Your Information</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Provide, maintain, and improve our services</li>
              <li>Process transactions and send related information</li>
              <li>Send technical notices, updates, and support messages</li>
              <li>Respond to your comments, questions, and customer service requests</li>
              <li>Monitor and analyze trends, usage, and activities</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">3. Information Sharing</h3>
            <p class="mb-4">We do not sell, trade, or otherwise transfer your personal information to third parties except as described in this policy:</p>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>With your consent</li>
              <li>To comply with legal obligations</li>
              <li>To protect our rights and safety</li>
              <li>With service providers who assist our operations</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">4. Data Security</h3>
            <p>We implement appropriate technical and organizational measures to protect your personal information against unauthorized access, alteration, disclosure, or destruction.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">5. Your Rights</h3>
            <p class="mb-4">You have the right to:</p>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Access your personal information</li>
              <li>Correct inaccurate information</li>
              <li>Delete your information</li>
              <li>Object to processing</li>
              <li>Data portability</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">6. Contact Us</h3>
            <p>If you have questions about this Privacy Policy, please contact us at privacy@pixeldreamer.com</p>
          </div>
          
          <div class="text-sm text-gray-400 border-t border-gray-700 pt-4">
            <p>Last updated: December 2024</p>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Terms of Service Modal -->
  <div id="termsModal" class="modal">
    <div class="modal-content">
      <div class="p-8">
        <div class="flex justify-between items-center mb-6">
          <h2 class="text-2xl font-bold font-display">Terms of Service</h2>
          <button class="text-gray-400 hover:text-white text-2xl" onclick="closeModal('termsModal')">&times;</button>
        </div>
        
        <div class="space-y-6 text-gray-300 max-h-96 overflow-y-auto">
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">1. Acceptance of Terms</h3>
            <p>By accessing and using PixelDreamer services, you accept and agree to be bound by the terms and provision of this agreement.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">2. Service Description</h3>
            <p class="mb-4">PixelDreamer provides AI-powered art generation services through:</p>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Mobile applications for iOS and Android</li>
              <li>Web-based API for developers</li>
              <li>Enterprise integration solutions</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">3. User Accounts</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>You must provide accurate and complete information</li>
              <li>You are responsible for maintaining account security</li>
              <li>You must notify us of any unauthorized use</li>
              <li>One person or entity may not maintain multiple accounts</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">4. API Usage Terms</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>API keys are non-transferable and confidential</li>
              <li>Usage is subject to rate limits and quotas</li>
              <li>Abuse or excessive usage may result in suspension</li>
              <li>Commercial use requires appropriate licensing</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">5. Content and Intellectual Property</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>You retain rights to content you create</li>
              <li>You grant us license to process and store your content</li>
              <li>You must not generate illegal or harmful content</li>
              <li>We reserve the right to remove violating content</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">6. Payment Terms</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Subscription fees are billed in advance</li>
              <li>No refunds for partial months</li>
              <li>Price changes require 30 days notice</li>
              <li>Failure to pay may result in service suspension</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">7. Limitation of Liability</h3>
            <p>Our liability is limited to the maximum extent permitted by law. We are not liable for indirect, incidental, or consequential damages.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">8. Termination</h3>
            <p>Either party may terminate this agreement at any time. Upon termination, your access to the service will cease immediately.</p>
          </div>
          
          <div class="text-sm text-gray-400 border-t border-gray-700 pt-4">
            <p>Last updated: December 2024</p>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- EULA Modal -->
  <div id="eulaModal" class="modal">
    <div class="modal-content">
      <div class="p-8">
        <div class="flex justify-between items-center mb-6">
          <h2 class="text-2xl font-bold font-display">End User License Agreement (EULA)</h2>
          <button class="text-gray-400 hover:text-white text-2xl" onclick="closeModal('eulaModal')">&times;</button>
        </div>
        
        <div class="space-y-6 text-gray-300 max-h-96 overflow-y-auto">
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">1. License Grant</h3>
            <p>PixelDreamer Technologies Inc. grants you a limited, non-exclusive, non-transferable license to use the PixelDreamer mobile application subject to the terms of this EULA.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">2. Permitted Uses</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Install and use the app on your personal devices</li>
              <li>Create and share artwork for personal or commercial use</li>
              <li>Access cloud features with valid account</li>
              <li>Use offline features when available</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">3. Restrictions</h3>
            <p class="mb-4">You may not:</p>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>Reverse engineer, decompile, or disassemble the app</li>
              <li>Remove or modify any proprietary notices</li>
              <li>Use the app for illegal purposes</li>
              <li>Attempt to gain unauthorized access to our systems</li>
              <li>Distribute or resell the application</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">4. Intellectual Property</h3>
            <p>The app and all related intellectual property rights are owned by PixelDreamer Technologies Inc. This EULA does not grant you any rights to our trademarks or service marks.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">5. User-Generated Content</h3>
            <ul class="list-disc list-inside space-y-2 ml-4">
              <li>You retain ownership of artwork you create</li>
              <li>You grant us license to process and store your content</li>
              <li>You are responsible for content you create and share</li>
              <li>We may remove content that violates our policies</li>
            </ul>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">6. Updates and Modifications</h3>
            <p>We may update the app from time to time. Updates may be automatically downloaded and installed. We reserve the right to modify or discontinue features.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">7. Privacy and Data</h3>
            <p>Your privacy is important to us. Please review our Privacy Policy to understand how we collect, use, and protect your information.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">8. Disclaimer of Warranties</h3>
            <p>The app is provided "as is" without warranties of any kind. We disclaim all warranties, express or implied, including merchantability and fitness for a particular purpose.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">9. Limitation of Liability</h3>
            <p>In no event shall PixelDreamer Technologies Inc. be liable for any indirect, incidental, special, or consequential damages arising out of your use of the app.</p>
          </div>
          
          <div>
            <h3 class="text-lg font-semibold text-white mb-3">10. Termination</h3>
            <p>This EULA is effective until terminated. Your rights under this EULA will terminate automatically if you fail to comply with any terms.</p>
          </div>
          
          <div class="text-sm text-gray-400 border-t border-gray-700 pt-4">
            <p>Last updated: December 2024</p>
            <p>PixelDreamer Technologies Inc.</p>
          </div>
        </div>
      </div>
    </div>
  </div>

  <script>
    // Flask Server Integration Functions
    const API_BASE_URL = window.location.origin;
    
    // Notification system
    function showNotification(message, type = 'info') {
      const notification = document.createElement('div');
      const colors = {
        success: 'from-green-500 to-emerald-600',
        info: 'from-blue-500 to-purple-600',
        error: 'from-red-500 to-red-600',
        warning: 'from-yellow-500 to-orange-600'
      };
      
      notification.className = `fixed top-6 right-6 bg-gradient-to-r ${colors[type]} text-white px-6 py-4 rounded-lg shadow-lg z-50 transform translate-x-full transition-all duration-300 max-w-sm`;
      notification.innerHTML = `
        <div class="flex items-center space-x-3">
          <div class="w-2 h-2 bg-white rounded-full animate-gentle-pulse"></div>
          <span class="font-medium">${message}</span>
        </div>
      `;
      
      document.body.appendChild(notification);
      
      setTimeout(() => notification.classList.remove('translate-x-full'), 100);
      setTimeout(() => {
        notification.classList.add('translate-x-full');
        setTimeout(() => document.body.removeChild(notification), 300);
      }, 4000);
    }
    
    // Modal functions
    function openModal(modalId) {
      document.getElementById(modalId).style.display = 'block';
      document.body.style.overflow = 'hidden';
    }
    
    function closeModal(modalId) {
      document.getElementById(modalId).style.display = 'none';
      document.body.style.overflow = 'auto';
    }
    
    // Close modal when clicking outside
    window.onclick = function(event) {
      if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
        document.body.style.overflow = 'auto';
      }
    }
    
    // API Key Generation
    async function generateAPIKey(event) {
      event.preventDefault();
      const form = event.target;
      const formData = new FormData(form);
      const email = formData.get('email') || form.querySelector('input[type="email"]').value;
      const plan = document.getElementById('planSelect').value;
      
      try {
        showNotification('🔑 Generating your API key...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/generate-key`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ email, plan })
        });
        
        const data = await response.json();
        
        if (data.success) {
          // Show API key result
          document.getElementById('apiKeyResult').classList.remove('hidden');
          document.getElementById('generatedAPIKey').textContent = data.api_key;
          document.getElementById('selectedPlan').textContent = data.plan_name;
          document.getElementById('monthlyLimit').textContent = data.monthly_limit;
          
          showNotification('✅ API key generated successfully!', 'success');
          form.reset();
        } else {
          showNotification('❌ Failed to generate API key: ' + data.error, 'error');
        }
      } catch (error) {
        showNotification('❌ Network error. Please try again.', 'error');
        console.error('API key generation error:', error);
      }
    }
    
    // Copy API key to clipboard
    function copyAPIKey() {
      const apiKey = document.getElementById('generatedAPIKey').textContent;
      navigator.clipboard.writeText(apiKey).then(() => {
        showNotification('📋 API key copied to clipboard!', 'success');
      }).catch(() => {
        showNotification('❌ Failed to copy API key', 'error');
      });
    }
    
    // Test API functionality
    async function testAPI() {
      const prompt = document.getElementById('apiPrompt').value;
      const style = document.getElementById('apiStyle').value;
      
      if (!prompt.trim()) {
        showNotification('⚠️ Please enter a prompt to test the API', 'warning');
        return;
      }
      
      try {
        showNotification('🚀 Testing API call...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/test-generate`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ prompt, style })
        });
        
        const data = await response.json();
        
        // Show API response
        document.getElementById('apiResponse').classList.remove('hidden');
        document.getElementById('apiResponseContent').innerHTML = `
          <div class="text-green-400">HTTP/1.1 200 OK</div>
          <div class="text-blue-400">Content-Type: application/json</div>
          <div class="text-gray-400">Response-Time: ${data.response_time}ms</div>
          <br>
          <div class="text-white">{</div>
          <div class="ml-4 text-yellow-400">"status": "success",</div>
          <div class="ml-4 text-yellow-400">"image_url": "${data.image_url}",</div>
          <div class="ml-4 text-yellow-400">"generation_time": "${data.generation_time}s",</div>
          <div class="ml-4 text-yellow-400">"style": "${data.style}",</div>
          <div class="ml-4 text-yellow-400">"resolution": "${data.resolution}"</div>
          <div class="text-white">}</div>
        `;
        
        showNotification('✅ API test successful!', 'success');
      } catch (error) {
        showNotification('❌ API test failed. Please try again.', 'error');
        console.error('API test error:', error);
      }
    }
    
    // Purchase API plan
    async function purchaseAPI(plan) {
      try {
        showNotification(`💳 Redirecting to checkout for ${plan} plan...`, 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/purchase`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ plan })
        });
        
        const data = await response.json();
        
        if (data.checkout_url) {
          window.open(data.checkout_url, '_blank');
        } else {
          openModal('apiModal');
        }
      } catch (error) {
        showNotification('❌ Purchase failed. Please try again.', 'error');
        console.error('Purchase error:', error);
      }
    }
    
    // Contact form submission
    async function submitContactForm(event) {
      event.preventDefault();
      const form = event.target;
      const formData = new FormData(form);
      
      try {
        showNotification('📧 Sending your message...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/contact`, {
          method: 'POST',
          body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
          showNotification('✅ Message sent successfully! We\'ll get back to you soon.', 'success');
          form.reset();
        } else {
          showNotification('❌ Failed to send message: ' + data.error, 'error');
        }
      } catch (error) {
        showNotification('❌ Network error. Please try again.', 'error');
        console.error('Contact form error:', error);
      }
    }
    
    // App download functions
    function downloadApp() {
      showNotification('📱 Redirecting to app stores...', 'info');
      // In production, these would be real app store links
      setTimeout(() => {
        showNotification('🎉 Thanks for your interest! App store links would open here.', 'success');
      }, 1000);
    }
    
    // Initialize page
    document.addEventListener('DOMContentLoaded', function() {
      // Smooth scrolling for navigation
      document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
          e.preventDefault();
          const target = document.querySelector(this.getAttribute('href'));
          if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
          }
        });
      });
      
      // Welcome message
      setTimeout(() => {
        showNotification('🚀 Welcome to PixelDreamer - Complete AI Art Platform!', 'success');
      }, 1500);
    });
    
    // Escape key to close modals
    document.addEventListener('keydown', function(event) {
      if (event.key === 'Escape') {
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
          if (modal.style.display === 'block') {
            modal.style.display = 'none';
            document.body.style.overflow = 'auto';
          }
        });
      }
    });
  </script>

  <!-- Flask Server Code (Embedded as comment for reference) -->
  <!--
  from flask import Flask, render_template_string, request, jsonify
  import secrets
  import time
  import json
  from datetime import datetime
  import smtplib
  from email.mime.text import MIMEText
  from email.mime.multipart import MIMEMultipart
  
  app = Flask(__name__)
  app.secret_key = 'your-secret-key-here'
  
  # In-memory storage (use database in production)
  api_keys = {}
  contact_messages = []
  
  @app.route('/')
  def index():
    return render_template_string(open(__file__).read())
  
  @app.route('/api/generate-key', methods=['POST'])
  def generate_api_key():
    try:
      data = request.get_json()
      email = data.get('email')
      plan = data.get('plan')
      
      if not email or not plan:
        return jsonify({'success': False, 'error': 'Missing email or plan'})
      
      # Generate API key
      api_key = f"pk_live_{secrets.token_hex(32)}"
      
      # Plan details
      plans = {
        'starter': {'name': 'Starter', 'limit': '1,000 calls', 'price': 29},
        'professional': {'name': 'Professional', 'limit': '10,000 calls', 'price': 99},
        'enterprise': {'name': 'Enterprise', 'limit': '100,000 calls', 'price': 499}
      }
      
      plan_info = plans.get(plan, plans['starter'])
      
      # Store API key
      api_keys[api_key] = {
        'email': email,
        'plan': plan,
        'created': datetime.now().isoformat(),
        'usage': 0,
        'limit': plan_info['limit']
      }
      
      return jsonify({
        'success': True,
        'api_key': api_key,
        'plan_name': plan_info['name'],
        'monthly_limit': plan_info['limit']
      })
      
    except Exception as e:
      return jsonify({'success': False, 'error': str(e)})
  
  @app.route('/api/test-generate', methods=['POST'])
  def test_generate():
    try:
      data = request.get_json()
      prompt = data.get('prompt')
      style = data.get('style', 'realistic')
      
      # Simulate API processing time
      time.sleep(0.5)
      
      return jsonify({
        'status': 'success',
        'image_url': f'https://api.pixeldreamer.com/images/generated_{secrets.token_hex(8)}.jpg',
        'generation_time': '2.8',
        'style': style,
        'resolution': '1024x1024',
        'response_time': 850
      })
      
    except Exception as e:
      return jsonify({'status': 'error', 'message': str(e)})
  
  @app.route('/api/purchase', methods=['POST'])
  def purchase_plan():
    try:
      data = request.get_json()
      plan = data.get('plan')
      
      # In production, integrate with Stripe/PayPal
      checkout_url = f"https://checkout.pixeldreamer.com/{plan}"
      
      return jsonify({
        'success': True,
        'checkout_url': checkout_url
      })
      
    except Exception as e:
      return jsonify({'success': False, 'error': str(e)})
  
  @app.route('/api/contact', methods=['POST'])
  def contact_form():
    try:
      # Get form data
      first_name = request.form.get('first_name')
      last_name = request.form.get('last_name')
      email = request.form.get('email')
      subject = request.form.get('subject')
      message = request.form.get('message')
      
      # Store message
      contact_message = {
        'id': len(contact_messages) + 1,
        'first_name': first_name,
        'last_name': last_name,
        'email': email,
        'subject': subject,
        'message': message,
        'timestamp': datetime.now().isoformat()
      }
      
      contact_messages.append(contact_message)
      
      # In production, send email notification
      # send_email_notification(contact_message)
      
      return jsonify({'success': True, 'message': 'Contact form submitted successfully'})
      
    except Exception as e:
      return jsonify({'success': False, 'error': str(e)})
  
  @app.route('/admin/messages')
  def admin_messages():
    # Simple admin interface (add authentication in production)
    return jsonify(contact_messages)
  
  @app.route('/admin/api-keys')
  def admin_api_keys():
    # Simple admin interface (add authentication in production)
    return jsonify(api_keys)
  
  if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
  -->
<script>(function(){function c(){var b=a.contentDocument||a.contentWindow.document;if(b){var d=b.createElement('script');d.innerHTML="window.__CF$cv$params={r:'9753d41435dd3d45',t:'MTc1NjIxNjU0My4wMDAwMDA='};var a=document.createElement('script');a.nonce='';a.src='/cdn-cgi/challenge-platform/scripts/jsd/main.js';document.getElementsByTagName('head')[0].appendChild(a);";b.getElementsByTagName('head')[0].appendChild(d)}}if(document.body){var a=document.createElement('iframe');a.height=1;a.width=1;a.style.position='absolute';a.style.top=0;a.style.left=0;a.style.border='none';a.style.visibility='hidden';document.body.appendChild(a);if('loading'!==document.readyState)c();else if(window.addEventListener)document.addEventListener('DOMContentLoaded',c);else{var e=document.onreadystatechange||function(){};document.onreadystatechange=function(b){e(b);'loading'!==document.readyState&&(document.onreadystatechange=e,c())}}}})();</script></body>
</html>
"""

###############################################################################
# Page content blocks
###############################################################################
HOME = """
<section class='hero'>
     <h1>Empowering Creativity with AI</h1>
     <p>I build intuitive tools that merge machine intelligence, beautiful design, and seamless UX.</p>
     <div style='display:flex;gap:1rem;flex-wrap:wrap;justify-content:center;margin-top:1.5rem;'>
          <a class='btn-primary' href='https://pixenik.art/gallery' target='_blank' rel='noopener'>Explore Gallery</a>
          <a class='btn-primary' href='mailto:shamecore@icloud.com'>📧 Email Me</a>
     </div>
</section>

<div class='container'>
     <h2 class='section-title'>🌟 Welcome</h2>
     <p><strong>Gary Makinson</strong> is a full‑stack engineer and AI specialist with 8+ years of experience. 
     If you'd like to collaborate or ask a question, just <a href='mailto:shamecore@icloud.com'>email me</a>.</p>

     <h2 class='section-title'>🚀 Featured Projects</h2>
     <ul>
          <li><strong>ImagineBot Ultra</strong> – Discord bot for AI art</li>
          <li><strong>Pixenik</strong> – iOS AI image generator app</li>
          <li><strong>mac.sh</strong> – Pose‑aware tracker with GPT commentary</li>
          <li><strong>SecurityCam AI</strong> – Smart RTSP camera system</li>
     </ul>

     <h2 class='section-title'>🎨 Gallery Sneak‑Peek</h2>
     <div class='gallery'>
          <img src='https://pixenik.art/images/20250511_160142_suepr_sad_man_hodlgina._rose_dtalind_ink_pen,_,.png' alt='AI Art 1'>
          <img src='https://pixenik.art/images/20250511_132732_milkyway_in_a_glass_bottle,_4k,_unreal_engine,_oct.png' alt='AI Art 2'>
          <img src='https://pixenik.art/images/20250511_131239_mother%E2%80%99s_day_,_,.png'>
     </div>
</div>
"""
EULA = """
<div class='container'>
     <h2 class='section-title'>📜 End User License Agreement (EULA)</h2>
     <p>This End User License Agreement ("Agreement") is a legal agreement between you ("User") and Pixenik, operated by Gary Makinson.</p>
     <h3>1. License Grant</h3>
     <p>You are granted a non‑exclusive, non‑transferable, revocable license to use the app for personal, non‑commercial purposes only.</p>
     <h3>2. Restrictions</h3>
     <ul><li>❌ No reverse engineering</li><li>❌ No illegal use</li><li>❌ No redistribution</li></ul>
     <h3>7. Limitation of Liability</h3>
     <p>Pixenik is provided “as is”. We are not liable for data loss or interruptions.</p>
</div>
"""

PRIVACY = """
<div class='container'>
     <h2 class='section-title'>🔐 Privacy Policy</h2>
     <p><strong>Effective Date:</strong> May 2025</p>
     <p>We log minimal data (IP & timestamp) for security. No selling or sharing.</p>
     <h3>Cookies</h3>
     <p>Only used to remember your dark/light mode preference.</p>
</div>
"""

GALLERY = """
<div class='container'>
     <h2 class='section-title'>🎨 AI Art Gallery</h2>
     <p>Live MidJourney‑style artwork generated with Pixenik.</p>
     <div class='gallery'>
          <img src='https://pixenik.art/images/20250503_015001_%E2%80%9Cgenerate_a_majestic,_hyper-realistic_pointillism-_fal_default.png' alt='Art 1'>
          <img src='https://pixenik.art/images/20250509_033423_portrait_photo_of_a_asia_old_warrior_chief,_tribal_fal_default.png' alt='Art 2'>
          <img src='https://pixenik.art/images/20250503_015659_%E2%80%9Cgenerate_a_majestic,_hyper-realistic_pointillism-_fal_default.png' alt='Art 3'>
     </div>
</div>
"""

###############################################################################
# Page registry
###############################################################################h9YLb9L4h9YLb9L4
PAGES: Dict[str, Dict[str, str]] = {
          "/": {"title": "Gary Makinson – AI Engineer & Creator", "description": "AI developer & creator of Pixenik", "content": HOME},
          "/eula": {"title": "Pixenik – EULA", "description": "Legal terms for Pixenik", "content": EULA},
          "/privacy": {"title": "Pixenik – Privacy", "description": "How we handle your data", "content": PRIVACY},
          "/gallery": {"title": "AI Art Gallery – Pixenik", "description": "Live AI artwork", "content": GALLERY},
}

###############################################################################
# Routes
###############################################################################
@app.route("/static/gen/<path:filename>")
def serve_generated(filename: str):
          return send_from_directory(GENERATED_DIR, filename)


def render_page(page_data: Dict[str, Any]):
          def _view():
                    log_visit(request.remote_addr or "0.0.0.0")
                    return render_template_string(
                              BASE_TEMPLATE,
                              title=page_data["title"],
                              description=page_data["description"],
                              content=page_data["content"],
                              navbar=NAVBAR,
                              footer=FOOTER,
                    )
     
          return _view

for route, pdata in PAGES.items():
          endpoint = route.strip("/") or "home"
          app.add_url_rule(route, endpoint, render_page(pdata))
     
###############################################################################
# Contact route (custom handling)
###############################################################################
@app.route("/contact", methods=["GET", "POST"])
def contact():
  log_visit(request.remote_addr or "0.0.0.0")
  sent = False
  message_status = ""
  
  if request.method == "POST":
    name = request.form.get("name", "Anonymous")
    email = request.form.get("email", "")
    message = request.form.get("message", "")
    telegram_send(f"📨 Contact form\n👤 {name}\n📧 {email}\n📝 {message}")
    try:
      send_email(name, email, message)
      sent = True
      message_status = "<p style='color:#28a745;font-weight:600;'>✉️ Thanks! Please wait while your email is being sent. You should receive a reply shortly.</p>"
    except Exception as e:
      message_status = f"<p style='color:red;'>❌ Failed to send email. Try again later.</p>"
      app.logger.warning(f"[EMAIL ERROR] {e}")
      
  content = f"""
  <div class='container' style='max-width:720px'>
    <h2 class='section-title'>📬 Contact</h2>
    {message_status}
    <form method='POST'>
      <input class='form-field' name='name' placeholder='Your Name' required>
      <input class='form-field' type='email' name='email' placeholder='Your Email' required>
      <textarea class='form-field' name='message' rows='6' placeholder='Your Message' required></textarea>
      <button class='btn-submit' type='submit'>Send ✉️</button>
    </form>
  </div>
  """
  return render_template_string(
    BASE_TEMPLATE,
    title="Contact Gary",
    description="Reach out to Gary",
    content=content,
    navbar=NAVBAR,
    footer=FOOTER
  )
  s
if __name__ == "__main__":
  app.run(host="0.0.0.0", port=443)
