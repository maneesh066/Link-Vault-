# 📘 LinkVault Complete Project & Technical Interview Manual
> **Beginner-Friendly Complete Guide for Architecture, Features, Code & Technical Interviews**

---

## 📖 Table of Contents
1. [Chapter 1: Simple Introduction & What is LinkVault?](#chapter-1-simple-introduction--what-is-linkvault)
2. [Chapter 2: Project Architecture (The Big Picture)](#chapter-2-project-architecture-the-big-picture)
3. [Chapter 3: Data Hierarchy & Database Schema](#chapter-3-data-hierarchy--database-schema)
4. [Chapter 4: Deep-Dive into Core Features](#chapter-4-deep-dive-into-core-features)
5. [Chapter 5: Step-by-Step User Guide](#chapter-5-step-by-step-user-guide)
6. [Chapter 6: Technical Interview Preparation Guide (Q&A)](#chapter-6-technical-interview-preparation-guide-qa)
7. [Chapter 7: Commands to Run, Test, and Maintain](#chapter-7-commands-to-run-test-and-maintain)

---

## Chapter 1: Simple Introduction & What is LinkVault?

### The Simple Analogy (Explain Like I'm 5)
Imagine you have a physical **study desk**. On your desk:
* You have **Folders** for broad subjects (e.g. *Programming*, *College*, *Design*).
* Inside each subject folder, you create **Notebook Sections** (e.g. *Python Study*, *ML Course Notes*).
* Inside each notebook section, you organize pages with **Sub-category dividers** (e.g. *Module 1 - Basics*, *Cheat Sheets*).
* On those pages, you pin **Web Bookmarks**, write **Notepad Notes**, upload **Images, PDFs & Videos**, and test yourself with **3D Study Flashcards**.

**LinkVault** is your digital study desk that automates all of this in a fast, private, and beautiful web app!

---

## Chapter 2: Project Architecture (The Big Picture)

LinkVault is built using the **Django Framework** following the **MVT (Model-View-Template)** architecture pattern:

```text
    USER BROWSER (HTML / CSS / JavaScript)
               │
               ▼ (Sends Request e.g., /section/1/)
      URL ROUTER (vault/urls.py)
               │
               ▼ (Directs to View)
       VIEW ENGINE (vault/views.py) ◄──► DATABASE (vault/models.py)
                                           (SQLite Database)
               │
               ▼ (Renders Data)
    TEMPLATE SCREEN (vault/templates/)
```

* **Model (`models.py`)**: Defines how data (Users, Categories, Sections, Links, Notes) is stored in SQLite.
* **View (`views.py`)**: The brain of the app processing requests, authorization checks, and data queries.
* **Template (`templates/`)**: The visual HTML files rendered in the browser.
* **Static CSS (`static/css/style.css`)**: Implements the Warm Obsidian, Amber & Emerald design system.

---

## Chapter 3: Data Hierarchy & Database Schema

The database model hierarchy flows cleanly from top to bottom:

```text
User (Authentication Account)
  └── Category (Top Folder e.g., Programming)
        └── Section (Study Collection e.g., Python Study)
              ├── SubCategory (e.g., Module 1 - Basics)
              └── ContentItem (Link, Note, Image, Video, File, Flashcard)
```

---

## Chapter 4: Deep-Dive into Core Features

### Feature 1: 🌐 Smart Link Favicons & Meta Previews
* **What it does**: Automatically displays website favicons and domain badges for links.
* **How it works behind the scenes**:
  1. `get_favicon(url)` in `views.py` extracts domain names (`python.org`) and fetches favicons via `https://www.google.com/s2/favicons?domain=python.org&sz=64`.
  2. Renders crisp icons next to stored links.

---

### Feature 2: 📝 Rich Markdown & Code Snippet Notepad
* **What it does**: Renders code notes with Prism.js syntax highlighting and a 1-click "Copy Code Snippet" button.
* **How it works behind the scenes**:
  1. Note text is rendered in `<pre><code class="language-python">`.
  2. Prism.js applies syntax colors, and "Copy" executes `navigator.clipboard.writeText()`.

---

### Feature 3: 📄 1-Click Section Export (PDF Print & Markdown)
* **What it does**: Generates printable PDF notes and downloadable `.md` files (`/section/<id>/export/`).

---

### Feature 4: 📋 Copy All Section Links
* **What it does**: Copies all web links stored inside a section to the clipboard with one click.

---

## Chapter 5: Step-by-Step User Guide

1. **Sign In**: Click "Get Started" on the homepage to open the Sign In / Create Account popup modal.
2. **Create a Section**: On the Workspace dashboard, click "+ Add New Section".
3. **Open Section**: Click "Open Section" on any section card to enter `/section/<section_id>/`.
4. **Add Sub-Categories & Resources**: Click "+ Sub-Category" or "+ Add Resource" to add Links, Notes, PDFs, Images, or Videos.
5. **Copy Links**: Click **"Copy All Links"** to copy every link in the section to your clipboard.
6. **Exporting**: Click **"Export / Print"** to print a PDF study sheet or download a `.md` file.

---

## Chapter 6: Technical Interview Preparation Guide (Q&A)

### 60-Second Elevator Pitch for Interviews
> *"LinkVault is a Django-based Personal Knowledge & Study Workspace designed to organize web bookmarks, code snippet notes, images, videos, and study resources into structured custom sections. I built it with Django MVT architecture, featuring domain favicon auto-fetching, Prism.js syntax highlighting, 1-click clipboard link copying, and printable PDF/Markdown export. All features are fully tested with automated Django unit test suites."*

---

### Top Technical Interview Questions & Answers

#### Q1: How is data privacy and multi-tenancy enforced across users?
* **Answer**: Every model query in Django views explicitly filters by the logged-in user (`request.user`), e.g., `Section.objects.filter(id=section_id, user=request.user)`. Also, views use the `@login_required` decorator to prevent unauthenticated access.

---

## Chapter 7: Commands to Run, Test, and Maintain

* **Run Local Development Server**:
  ```bash
  python manage.py runserver
  ```
* **Apply Database Migrations**:
  ```bash
  python manage.py makemigrations
  python manage.py migrate
  ```
* **Execute Unit Test Suite**:
  ```bash
  python manage.py test
  ```
