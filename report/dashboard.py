"""FastHTML dashboard for employee performance and recruitment risk."""
from pathlib import Path
import sys
import matplotlib.pyplot as plt
from fasthtml.common import *

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python-package"))
from employee_events import Employee, Team

try:
    import joblib
    predictor = joblib.load(ROOT / "assets" / "model.pkl")
except Exception:
    predictor = None


def _risk(model, entity_id):
    """Return a recruitment-risk probability for an entity."""
    data = model.model_data(entity_id)
    if predictor is None or data.empty:
        return 0.0
    try:
        return float(predictor.predict_proba(data)[:, 1].mean())
    except Exception:
        return 0.0


def _charts(model, entity_id):
    """Build performance and risk chart images."""
    counts = model.event_counts(entity_id).fillna(0)
    fig, ax = plt.subplots(figsize=(7, 3))
    if not counts.empty:
        counts = counts.set_index("event_date").sort_index().cumsum()
        counts[["positive_events", "negative_events"]].plot(ax=ax)
    ax.set_title("Cumulative Performance Events")
    ax.set_ylabel("Events")
    fig.tight_layout()
    perf = ROOT / "assets" / "performance.png"
    fig.savefig(perf, dpi=120)
    plt.close(fig)
    risk = _risk(model, entity_id)
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(["Recruitment risk"], [risk], color="#d95f59")
    ax.set_xlim(0, 1)
    ax.set_xlabel("Probability")
    ax.set_title("Predicted Recruitment Risk")
    fig.tight_layout()
    risk_path = ROOT / "assets" / "risk.png"
    fig.savefig(risk_path, dpi=120)
    plt.close(fig)
    return perf, risk_path, risk


def render(entity_id, model):
    """Render a complete dashboard page."""
    label = model.username(entity_id)[0][0]
    perf, risk_path, risk = _charts(model, entity_id)
    notes = model.notes(entity_id)
    rows = [Tr(Th("Date"), Th("Note"))]
    rows += [Tr(Td(str(row.note_date)), Td(str(row.note))) for row in notes.itertuples()]
    return Title(f"{model.name.title()} Performance"), Main(
        H1(f"{label}: {model.name.title()} Performance"),
        P(f"Predicted recruitment risk: {risk:.1%}"),
        P(A("Employee view", href="/employee/1"), " | ", A("Team view", href="/team/1")),
        H2("Performance"), Img(src="/assets/performance.png", alt="Performance chart"),
        H2("Recruitment risk"), Img(src="/assets/risk.png", alt="Risk chart"),
        H2("Recent notes"), Table(*rows, cls="data-table"),
    )


app, rt = fast_app(static_path=str(ROOT / "assets"))


@rt("/")
def get():
    return render(1, Employee())


@rt("/employee/{id}")
def employee(id: str):
    return render(int(id), Employee())


@rt("/team/{id}")
def team(id: str):
    return render(int(id), Team())


if __name__ == "__main__":
    serve()
