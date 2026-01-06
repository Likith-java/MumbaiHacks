# 🌬️ SurgeSense Respire

**SurgeSense Respire** is an Agentic AI command assistant designed to help hospitals in Delhi and North India preemptively manage respiratory patient surges. By analyzing real-time environmental data through a **custom-built LLM reasoning engine**, the system provides actionable, 7-day surge risk assessments and hospital resource recommendations.

This project was developed for **MumbaiHacks 2025**, a Guinness World Record-recognized event for the largest Agentic AI hackathon.

---

## 🧩 The Problem
Every winter, hospitals in North India face massive, unpredicted spikes in respiratory distress cases due to severe air pollution and seasonal crop burning.
* **The Gap:** Hospitals often realize they are overloaded only after Emergency Room (ER) wards are at full capacity.
* **The Risk:** This leads to oxygen shortages, staff exhaustion, and increased patient risk due to delayed care.

## 💡 The Solution
SurgeSense Respire acts as an autonomous "Command Assistant." Unlike static dashboards, it **senses** the environment, **reasons** through the data using our custom LLM logic, and **recommends** specific hospital actions before the crisis hits.

### ⚙️ The Agentic Architecture
The system is powered by specialized AI Agents that work together:
* **📥 Ingest Agent:** Pulls real-time AQI and weather data via the OpenAQ API.
* **🧠 Reasoning Agent (Custom LLM):** Our core innovation. Instead of traditional forecasting, we built a custom LLM logic that interprets environmental triggers (like PM2.5 spikes) and historical patterns to detect upcoming surge risks.
* **🚨 Alert Agent:** Pushes prioritized advisories to the hospital dashboard and patient alert systems.

---

## 🛠️ Tech Stack
* **Frontend:** ReactJS (for a fast, responsive, and modern user interface)
* **Backend:** Python (FastAPI)
* **Intelligence:** Custom-built LLM reasoning engine (powered by Gemini API)
* **Data Sources:** OpenAQ API

## 🚀 Key Impact Goals
| Metric | Target |
| :--- | :--- |
| **Prediction Horizon** | 7 Days Ahead |
| **ER Wait Time** | ↓ 20–30% through early staffing |
| **Stock-outs** | ↓ 50% through early resource alerts |

---

## 📖 Beginner-Friendly Glossary
* **Agentic AI:** A type of AI that doesn't just chat; it can use tools and take independent actions (like checking the weather or sending alerts) to achieve a specific goal.
* **LLM (Large Language Model):** The "brain" of our system. It is an AI trained to understand and reason through complex information much like a human expert would.
* **ReactJS:** A powerful tool used to build the "face" of our application (the frontend), making it interactive and easy for doctors to use.
* **API (Application Programming Interface):** A digital bridge that allows our system to talk to other services, like grabbing live pollution data from global monitoring stations.

---

## 🏆 Hackathon Recognition
* **Event:** MumbaiHacks 2025 (Nov 28–29, 2024).
* **Location:** NESCO, Goregaon, Mumbai.
* **Achievement:** Selected as one of 3,500 participants from 20,000+ applicants across India for this Guinness World Record event.
* **Team:** Likith V Shetty, Komalbelge, and Aakanksha.

---

## 🔧 Installation & Setup

### 1. Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
