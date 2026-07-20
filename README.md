# 🔐 LinkVault - Personal Knowledge & Study Workspace

LinkVault is a feature-packed Django web application designed to store, classify, search, and export web links, code notes, images, videos, documents, and 3D study flashcards.

---

## 🚀 Docker Hosting & Quickstart

### Option 1: Run with Docker Compose (Recommended)

To run LinkVault locally or on any server using Docker Compose:

1. **Build and Start Container**:
   ```bash
   docker-compose up -d --build
   ```

2. **Access Application**:
   Open your browser and navigate to `http://localhost:8000`.

3. **Stop Container**:
   ```bash
   docker-compose down
   ```

### Option 2: Build & Run with Docker CLI

1. **Build Image**:
   ```bash
   docker build -t linkvault:latest .
   ```

2. **Run Container**:
   ```bash
   docker run -d -p 8000:8000 --name linkvault_app linkvault:latest
   ```

---

## 💻 Local Development Setup (Without Docker)

1. **Create & Activate Virtual Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Database Migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Start Development Server**:
   ```bash
   python manage.py runserver
   ```

5. **Run Unit Tests**:
   ```bash
   python manage.py test
   ```

---

## 🛠 Features

- 🌐 Auto domain favicons for link bookmarks
- 📝 Prism.js syntax highlighted Markdown notes with 1-click code copying
- 📄 1-click Section PDF export & Markdown downloads
- 📋 1-click copy for all links in a section
- 🎴 Interactive 3D flip-card study mode
- 🔒 Secure per-user multi-tenancy & shareable resource tokens
