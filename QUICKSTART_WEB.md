# JARVIS Web - Quick Start Guide

## 🎯 Get Started in 3 Steps

### Step 1: Start the Server

**On Windows:**
Double-click `start_web_server.bat`

Or open PowerShell/Command Prompt in the jarvis folder and run:
```bash
python web_launcher.py
```

**On Mac/Linux:**
```bash
python3 web_launcher.py
```

### Step 2: Open in Browser

When the server starts, you'll see output like:
```
============================================================
🤖 JARVIS Web Server Started
============================================================
Open the following URL in your browser:

  📱 Local: http://localhost:8080
  🌐 Network: http://192.168.1.100:8080

============================================================
```

### Step 3: Start Using JARVIS!

Click the URL or copy it to your browser. You'll see the JARVIS web interface with:
- Chat input box
- Quick action buttons
- Real-time responses
- Connection status indicator

## 💻 Access Methods

### Local Access (Same Computer)
```
http://localhost:8080
```

### Network Access (Other Devices)
```
http://<your-ip>:8080
```

To find your IP address:
- **Windows**: Open Command Prompt and type `ipconfig` (look for IPv4 Address)
- **Mac/Linux**: Open Terminal and type `ifconfig` or `hostname -I`

Example: `http://192.168.1.100:8080`

## 🚀 Advanced Options

### Custom Port
```bash
python web_launcher.py --port 9000
```

### Verbose Logging
```bash
python web_launcher.py --verbose
```

### Specific Host Binding
```bash
python web_launcher.py --host 192.168.1.100
```

## 🌐 Web Features

✅ **Beautiful Dark Theme** - Easy on the eyes
✅ **Responsive Design** - Works on phones, tablets, computers
✅ **Real-time Responses** - Instant feedback from JARVIS
✅ **Chat History** - Keep track of your conversation
✅ **Quick Actions** - Pre-configured common commands
✅ **Status Indicator** - See if JARVIS is connected
✅ **Keyboard Shortcuts** - Press Enter to send commands

## 📱 Mobile Access

1. Start the web server on your computer
2. Find your local IP address
3. On your phone/tablet, go to: `http://<your-ip>:8080`
4. The interface automatically adapts to your screen size

## 🔧 Troubleshooting

### Port Already in Use
If port 8080 is taken, use a different port:
```bash
python web_launcher.py --port 8081
```

### Firewall Issues
- Windows Defender Firewall may block the server
- Add an exception for Python or allow the connection when prompted

### Can't Access from Another Device
- Check that both devices are on the same network
- Ensure your firewall allows traffic on the port
- Verify you're using the correct IP address

### Commands Not Working
- Make sure JARVIS core features are working
- Check console output for error messages
- Verify your internet/network connection

## 🎨 Customization

### Change Colors
Edit `web/style.css` and modify the `--primary` variable:
```css
:root {
    --primary: #2563eb;  /* Change this color */
}
```

### Add Quick Actions
Edit `web/index.html` and add buttons in the Quick Commands section:
```html
<button class="action-button" data-command="Your command here">
    <span class="action-icon">🎯</span>
    <span class="action-label">Label</span>
</button>
```

## 📦 System Requirements

- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Your computer and other devices on the same network (for remote access)

## 🔐 Security Notes

- The web interface is designed for local networks
- Do not expose to the internet without proper security measures
- Use a VPN for remote access to your home network
- Consider adding authentication for production use

## 📚 More Information

- See `web/README.md` for detailed API documentation
- Check main JARVIS README for core features
- Review `jarvis_web.py` for server configuration options

## 🆘 Need Help?

1. Check the console output for error messages
2. Review the troubleshooting section above
3. Ensure JARVIS core is functioning properly
4. Try accessing from the same computer first (localhost)

---

**You're all set! Enjoy JARVIS on the web! 🚀**
