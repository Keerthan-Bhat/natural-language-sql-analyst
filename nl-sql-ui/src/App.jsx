import { useState } from "react";
import axios from "axios";
import { Bar, Line } from "react-chartjs-2";
import {
  Chart,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement
} from "chart.js";
import "./App.css";

Chart.register(CategoryScale, LinearScale, BarElement, PointElement, LineElement);

export default function App() {
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);

  // 🔹 QUERY HISTORY STATE (with persistence)
  const [history, setHistory] = useState(() => {
    const saved = localStorage.getItem("query_history");
    return saved ? JSON.parse(saved) : [];
  });

  const askQuestion = async () => {
    if (!question.trim()) return;

    setLoading(true);
    try {
      const res = await axios.post("http://127.0.0.1:8000/nl-query", { question });
      setResponse(res.data);

      const entry = {
        question,
        sql: res.data.sql,
        rows: res.data.rows,
        chart: res.data.chart,
        explanation: res.data.explanation,
        time: new Date().toLocaleTimeString()
      };

      const updated = [entry, ...history].slice(0, 10);
      setHistory(updated);
      localStorage.setItem("query_history", JSON.stringify(updated));

    } catch (err) {
      setResponse({ error: err.message });
    }
    setLoading(false);
  };

  // 🔹 Load a past query
  const loadFromHistory = (item) => {
    setQuestion(item.question);
    setResponse({
      sql: item.sql,
      rows: item.rows,
      chart: item.chart,
      explanation: item.explanation
    });
  };

  // 🔹 Clear history
  const clearHistory = () => {
    setHistory([]);
    localStorage.removeItem("query_history");
  };

  // 🔹 Download CSV
  const downloadCSV = () => {
    if (!response?.rows?.length) return;

    const headers = Object.keys(response.rows[0]);
    const csv = [
      headers.join(","),
      ...response.rows.map(r =>
        headers.map(h => `"${r[h] ?? ""}"`).join(",")
      )
    ].join("\n");

    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "query_results.csv";
    a.click();

    URL.revokeObjectURL(url);
  };

  const renderTable = () => {
    if (!response?.rows?.length) return null;
    const cols = Object.keys(response.rows[0]);

    return (
      <table className="table">
        <thead>
          <tr>{cols.map(c => <th key={c}>{c}</th>)}</tr>
        </thead>
        <tbody>
          {response.rows.map((r, i) => (
            <tr key={i}>
              {cols.map(c => (
                <td key={c}>
                  {typeof r[c] === "number"
                    ? r[c].toLocaleString(undefined, { maximumFractionDigits: 2 })
                    : r[c]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    );
  };

  const renderChart = () => {
    if (!response?.chart || !response?.rows?.length) return null;

    const x = response.chart.x
      ? response.rows.map(r => r[response.chart.x])
      : response.rows.map((_, i) => `Row ${i + 1}`);

    const y = response.rows.map(r => r[response.chart.y]);

    const data = {
      labels: x,
      datasets: [
        {
          label: response.chart.y,
          data: y,
          backgroundColor: "#4a7dff",
          borderColor: "#7aa2ff",
          borderWidth: 2
        }
      ]
    };

    const options = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: "#e6e6e6" } } },
      scales: {
        x: { ticks: { color: "#e6e6e6" } },
        y: { ticks: { color: "#e6e6e6" } }
      }
    };

    if (response.chart.type === "bar")
      return <Bar data={data} options={options} />;

    if (response.chart.type === "line")
      return <Line data={data} options={options} />;

    return null;
  };

  return (
    <div className="app">
      {/* Sidebar */}
      <div className="sidebar">
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <h3>Query History</h3>
          {history.length > 0 && (
            <button
              onClick={clearHistory}
              style={{ fontSize: 12, background: "#444" }}
            >
              Clear
            </button>
          )}
        </div>

        {history.length > 0 ? (
          <ul className="history-list">
            {history.map((h, i) => (
              <li
                key={i}
                className="history-item"
                onClick={() => loadFromHistory(h)}
              >
                <strong>{h.time}</strong><br />
                {h.question.slice(0, 50)}...
              </li>
            ))}
          </ul>
        ) : (
          <p style={{ color: "#888" }}>No queries yet.</p>
        )}
      </div>

      {/* Main */}
      <div className="main-content">
        <h1>Natural-Language SQL Analyst</h1>

        <textarea
          rows={4}
          placeholder="Ask a question about your data..."
          value={question}
          onChange={e => setQuestion(e.target.value)}
        />

        <button onClick={askQuestion} disabled={loading}>
          {loading ? "Analyzing..." : "Run Query"}
        </button>

        {response?.sql && (
          <div className="section">
            <h3>Generated SQL</h3>
            <pre>{response.sql}</pre>
          </div>
        )}

        {response?.explanation && (
          <div className="section">
            <h3>Explanation</h3>
            <p>{response.explanation}</p>
          </div>
        )}

        {response?.chart && (
          <div className="section">
            <h3>Data Visualization</h3>
            <div className="chart-container">
              {renderChart()}
            </div>
          </div>
        )}

        {response?.rows?.length > 0 && (
          <div className="section">
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <h3>Query Results</h3>
              <button onClick={downloadCSV}>
                Download CSV
              </button>
            </div>
            {renderTable()}
          </div>
        )}

        {response?.error && (
          <div className="error">
            <strong>Error:</strong> {response.error}
          </div>
        )}
      </div>
    </div>
  );
}
