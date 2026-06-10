# RiverLink Technologies - Corporate Website & Infrastructure Portfolio

A high-performance, modern, and visually striking business platform designed and engineered for **RiverLink Technologies**, a professional digital solutions agency focusing on local web modernization and enterprise-grade infrastructure.

---

## 🚀 Vision & Strategy
* **Slogan:** "Connect. Build. Grow."
* **Focus:** Helping local West Michigan businesses scale by bringing big-tech web design, optimized performance, and custom software systems to standard marketing websites.
* **Architecture Philosophy:** Ultra-fast, responsive, zero-framework vanilla frontend backed by a robust, secure, and isolated administrative server environment.

---

## 🎨 Frontend Design & User Experience Features
This repository contains the complete frontend codebase, custom-crafted to deliver a premium user experience without relying on bulky Javascript frameworks.

### 1. Modern High-End Visual Aesthetics
* **Deep Dark Theme:** Engineered using solid pure black (`#000000`) headers and footers to seamlessly blend branding assets.
* **Continuous Wave Animation:** Features a customized CSS wave motion script in the hero section to reflect the active "River" theme.
* **Glassmorphism Components:** Uses semi-transparent background cards with hardware-accelerated `backdrop-filter: blur()` overlays for deep visual depth.
* **Animated Microinteractions:** Implemented sleek, dynamic line-sliding animations on hover for desktop navigation links.

### 2. Standalone Mobile App (PWA) Integration
* **Fixed Bottom Navigation:** Traditional hidden "hamburger" menus have been discarded. Standard mobile layouts feature an elegant, fixed-tab bottom bar matching native iOS/Android system bars.
* **One-Hand Usability:** Optimized bottom action bar coordinates natural hand posture on mobile devices.
* **PWA Metadata:** Configured complete standalone web-app integration (`apple-mobile-web-app-capable`) so the site operates like a native app when pinned to user home screens.

### 3. Scroll-Activated Dynamic Header
* High-visibility headers shrink gracefully from `130px` down to `85px` on scroll, maintaining constant navigation access without eating screen vertical real estate on laptops and smaller displays.

### 4. Interactive Cursor-Glow Tracker
* Built a custom JS-driven spotlight cursor glow that tracks and floats beneath mouse coordinates to illuminate modern glassmorphic panels dynamically.

---

## 🛡️ Administrative Infrastructure & Security Architecture
*Note: In alignment with security best practices, the live SQLite log databases, SSL keys, and active OTP dynamic credentials are kept isolated on our secure production environment. However, the fully sanitized production-grade Python backend source code and monitor scripts are included in this repository under the `/backend` directory to showcase our full-stack engineering expertise.*

A major component of RiverLink's digital platform is its private administrative telemetry panel. This secure system was custom-engineered to measure visitor activity, harden servers, and protect infrastructure:

### 1. Dual-Pronged Telemetry Tracking
* **Server-Side Logs:** A custom Python daemon (`nginx_monitor.py`) tails server access logs in real time, detecting search crawlers, browser scrapers, and malicious scans trying to access hidden resources (e.g., `.env`), flagging anomalous behavior instantly.
* **Client-Side Fingerprinting:** Collects unblockable hardware hashes—including WebGL GPU render engines, local system font bounding boxes, HTML5 Canvas render signatures, and AudioContext audio-stack buffers—to accurately identify repeat visitors without cookies.
* **Geographic Resolution:** Fully integrated with MaxMind GeoLite2 City/ASN databases to resolve visitor ISP, ASN, and geographic lat/long coordinate locations securely.

### 2. High-Security Single-Use OTP (One-Time Password) & Session Hardening
* Access to the analytics dashboard `/analytics` is protected by a terminal-based OTP system.
* Admins execute a private Python tool `otp` on the host command-line to write a randomly generated, cryptographically secure 15-character token to a system file with strict permissions (`0o600`).
* The Flask server matches incoming login credentials against this file, and **immediately destroys the OTP** upon success, rendering replay attacks impossible.
* **Session Hardening:** After verification, instead of using a static cookie, the server generates a cryptographically secure 256-bit dynamic session token (`secrets.token_hex(32)`), stores it in-memory, and sets it on the client as a secure (`Secure`), scripting-locked (`HttpOnly`), and context-restricted (`SameSite=Strict`) cookie. Unauthenticated enumeration attempts are automatically throttled with artificial latency to block brute-force scanners.

---

## ⚙️ Server & Nginx Deployment Configuration
A copy of our production Nginx server configuration (`nginx.conf`) is included to showcase real-world system optimization:
* **HTTPS Enforcement:** Strict redirects from port 80 to port 443 with HSTS (`Strict-Transport-Security`).
* **Caching Control:** Prevent index page caching to ensure users instantly receive updates, while leveraging aggressive gzip compression on styles, scripts, and HTML assets for instant loading speeds.
* **Infrastructure Proxying:** Securely routes `/api` telemetry requests internally to the local port `5000` Python backend while hiding port exposure.

---

## 🛠️ Technology Stack
* **Frontend:** Vanilla HTML5, CSS3, ES6 JavaScript, Google Fonts (Plus Jakarta Sans).
* **Payment Integration:** Secure, customized Stripe payment link redirection for client subscriptions.
* **Contact Form:** High-performance, spam-blocked direct integration with Web3Forms API.
* **Web Server:** Nginx with SSL/TLS configurations.

---

*Designed and engineered in Michigan, USA.*
