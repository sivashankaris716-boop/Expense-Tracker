# 💰 Smart Expense Tracker

A modern, full-featured personal finance dashboard built with **Python** and **Streamlit**. Track income and expenses, visualize spending patterns with interactive charts, manage a monthly budget, and receive AI-style financial insights — all in a clean, responsive UI with dark/light mode.

---

## ✨ Features

### 📊 Dashboard
- Colorful metric cards for Total Income, Total Expenses, Current Balance, and Budget Remaining
- Quick view of recent transactions
- At-a-glance income vs. expense and category breakdown charts

### ➕ Add Transaction
- Add Income or Expense entries
- Fields: Amount, Category, Date, Description, Type
- Built-in input validation

### 🗂️ Categories
Food · Transport · Shopping · Entertainment · Bills · Education · Health · Salary · Others

### 📈 Analytics
- Pie chart — expenses by category
- Monthly income vs. expenses bar chart
- Daily spending trend line chart
- Top spending categories chart
- Full transaction history table

### 🎯 Budget Manager
- Set a custom monthly budget
- Visual progress bar + gauge chart for utilization
- ⚠️ Warning at 80% usage, 🚨 Danger alert at 100%+ usage

### 🤖 AI Insights
- Highest spending category
- Estimated monthly savings & savings rate
- Suggestions to cut back on discretionary spending
- Weekly spending summary

### 🔍 Search & Filters
- Filter by date range, category, and transaction type
- Search transactions by description
- Inline **edit** and **delete** support

### 📤 Export
- Export all transactions to CSV
- Export a plain-text summary report

### 🎨 UI
- Sidebar navigation with icons/emojis
- Dark / Light mode toggle
- Responsive, card-based, modern layout

---

## 🛠️ Technologies Used

| Tech | Purpose |
|---|---|
| **Python** | Core language |
| **Streamlit** | Web app framework / UI |
| **Pandas** | Data manipulation |
| **Plotly** | Interactive charts |
| **SQLite** | Persistent data storage |

---

## 📁 Project Structure

```
ExpenseTracker/
├── app.py             # Main Streamlit app (UI + navigation)
├── database.py         # SQLite database operations
├── analytics.py         # Plotly chart-building functions
├── ai_insights.py       # Rule-based smart insights engine
├── utils.py            # Shared helpers, categories, filters, export
├── requirements.txt     # Python dependencies
└── README.md           # Project documentation
```

---

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/ExpenseTracker.git
   cd ExpenseTracker
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## ▶️ Running the Application

```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`. A SQLite database file (`expense_tracker.db`) will be created automatically on first run.

---

## 📸 Screenshots

> _Add screenshots of the Dashboard, Analytics, and Budget Manager pages here once deployed._

| Dashboard | Analytics | Budget Manager |
|---|---|---|
| _screenshot_ | _screenshot_ | _screenshot_ |

---

## 🚀 Future Enhancements

- 🔐 User login & multi-user support
- 🧾 Receipt image upload with OCR
- 📄 PDF report generation
- ☁️ Cloud sync / data backup & restore
- 🔔 Recurring transaction reminders
- 📱 Native mobile-friendly layout
- 🤖 Integration with a real LLM for deeper financial advice

---

## 📄 License

This project is open-source and available for personal or portfolio use.

---

*Built with ❤️ using Streamlit, Pandas & Plotly.*
