import ast
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Survey Insights Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data.csv"
DATETIME_COLUMNS = ["evaluated_at", "checked_at", "created_at", "updated_at", "labeled_at"]
LIST_COLUMNS = ["tags", "themes", "risk_flags"]


def parse_list_cell(value):
    if pd.isna(value) or value in ("", "[]"):
        return []
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    try:
        parsed = ast.literal_eval(str(value))
        if isinstance(parsed, list):
            return [str(x).strip() for x in parsed if str(x).strip()]
    except Exception:
        pass
    return [str(value).strip()]


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    for col in DATETIME_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    df["risk_flag_bool"] = df["risk_flag"].astype(str).str.lower().isin(["t", "true", "1", "yes"])
    df["should_display_bool"] = df["should_display"].astype(str).str.lower().isin(["t", "true", "1", "yes"])

    for col in LIST_COLUMNS:
        df[f"{col}_list"] = df[col].apply(parse_list_cell)

    df["risk_level"] = pd.cut(
        df["severity"],
        bins=[-0.01, 0.25, 0.50, 0.75, 1.0],
        labels=["Low", "Medium", "High", "Critical"],
    ).astype("object").fillna("Unknown")

    return df


def top_items(df: pd.DataFrame, list_col: str, top_n: int = 8) -> pd.DataFrame:
    exploded = df.explode(list_col)
    exploded = exploded[exploded[list_col].notna() & (exploded[list_col] != "")]
    if exploded.empty:
        return pd.DataFrame(columns=["item", "count"])

    return (
        exploded.groupby(list_col)
        .size()
        .reset_index(name="count")
        .rename(columns={list_col: "item"})
        .sort_values(["count", "item"], ascending=[False, True])
        .head(top_n)
    )


def build_summary(df: pd.DataFrame) -> str:
    total = len(df)
    if total == 0:
        return "Seçili filtrelerle eşleşen kayıt yok."

    risk_rate = (df["risk_flag_bool"].mean() * 100) if total else 0
    dominant_sentiment = (
        df["sentiment"].value_counts().index[0] if df["sentiment"].notna().any() else "unknown"
    )
    top_theme_df = top_items(df, "themes_list", 1)
    top_theme = top_theme_df.iloc[0]["item"] if not top_theme_df.empty else "tema yok"

    return (
        f"Toplam **{total}** kayıt var. Baskın duygu **{dominant_sentiment}**. "
        f"Riskli kayıt oranı **%{risk_rate:.1f}**. En sık görülen tema **{top_theme}**."
    )


def render_kpis(df: pd.DataFrame) -> None:
    total = len(df)
    risk_count = int(df["risk_flag_bool"].sum())
    avg_score = df["score"].mean() if total else 0
    avg_conf = df["confidence"].mean() if total else 0
    display_count = int(df["should_display_bool"].sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Toplam kayıt", f"{total:,}")
    c2.metric("Riskli kayıt", f"{risk_count:,}")
    c3.metric("Ort. skor", f"{avg_score:.2f}")
    c4.metric("Gösterilebilir kayıt", f"{display_count:,}")
    st.caption(f"Ortalama model confidence: **{avg_conf:.2f}**")


def render_charts(df: pd.DataFrame) -> None:
    col1, col2 = st.columns(2)

    with col1:
        sentiment_counts = df["sentiment"].value_counts().reset_index()
        sentiment_counts.columns = ["sentiment", "count"]
        if not sentiment_counts.empty:
            fig = px.bar(sentiment_counts, x="sentiment", y="count", title="Sentiment dağılımı")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sentiment verisi yok.")

        risk_counts = df["risk_level"].value_counts().reindex(["Low", "Medium", "High", "Critical", "Unknown"], fill_value=0).reset_index()
        risk_counts.columns = ["risk_level", "count"]
        fig = px.bar(risk_counts, x="risk_level", y="count", title="Risk seviyesi dağılımı")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        action_counts = df["action"].fillna("unknown").value_counts().reset_index()
        action_counts.columns = ["action", "count"]
        fig = px.pie(action_counts, names="action", values="count", title="Önerilen aksiyonlar")
        st.plotly_chart(fig, use_container_width=True)

        timeline = df.dropna(subset=["evaluated_at"]).copy()
        if not timeline.empty:
            timeline["date"] = timeline["evaluated_at"].dt.date
            timeline_counts = timeline.groupby("date").size().reset_index(name="count")
            fig = px.line(timeline_counts, x="date", y="count", markers=True, title="Değerlendirme zaman çizgisi")
            st.plotly_chart(fig, use_container_width=True)


def render_tables(df: pd.DataFrame) -> None:
    st.subheader("Öne çıkan başlıklar")
    a, b, c = st.columns(3)
    with a:
        st.markdown("**Temalar**")
        st.dataframe(top_items(df, "themes_list"), use_container_width=True, hide_index=True)
    with b:
        st.markdown("**Etiketler**")
        st.dataframe(top_items(df, "tags_list"), use_container_width=True, hide_index=True)
    with c:
        st.markdown("**Risk flag detayları**")
        st.dataframe(top_items(df, "risk_flags_list"), use_container_width=True, hide_index=True)

    st.subheader("Öncelikli kayıtlar")
    priority = df.sort_values(["risk_flag_bool", "severity", "confidence"], ascending=[False, False, False])
    preview_cols = [
        "survey_id",
        "sentiment",
        "score",
        "confidence",
        "severity",
        "risk_flag_bool",
        "display_label",
        "summary",
        "action",
    ]
    st.dataframe(priority[preview_cols].head(100), use_container_width=True, hide_index=True)


def render_download(df: pd.DataFrame) -> None:
    export_cols = [
        "survey_id",
        "participant_id",
        "question_id",
        "sentiment",
        "score",
        "severity",
        "confidence",
        "risk_flag",
        "display_label",
        "summary",
        "action",
    ]
    csv_bytes = df[export_cols].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Filtrelenmiş veriyi CSV indir",
        data=csv_bytes,
        file_name="filtered_survey_insights.csv",
        mime="text/csv",
    )


def main() -> None:
    st.title("📊 Survey Insights Dashboard")
    st.caption("Python-only çözüm — Streamlit ile hazırlanmış yönetici ekranı")

    if not DATA_PATH.exists():
        st.error("data.csv dosyası bulunamadı. app.py ile aynı klasörde olmalı.")
        st.stop()

    df = load_data(str(DATA_PATH))

    survey_ids = [str(x) for x in sorted(df["survey_id"].dropna().unique().tolist())]
    sentiments = sorted(df["sentiment"].dropna().unique().tolist())
    actions = sorted(df["action"].dropna().unique().tolist())

    with st.sidebar:
        st.header("Filtreler")
        selected_survey = st.selectbox("survey_id", options=["Tümü"] + survey_ids)
        selected_sentiments = st.multiselect("Sentiment", options=sentiments, default=sentiments)
        selected_actions = st.multiselect("Action", options=actions, default=actions)
        min_confidence = st.slider("Minimum confidence", 0.0, 1.0, 0.0, 0.05)
        min_severity = st.slider("Minimum severity", 0.0, 1.0, 0.0, 0.05)
        only_risky = st.checkbox("Sadece riskli kayıtlar", value=False)

    filtered = df.copy()
    if selected_survey != "Tümü":
        filtered = filtered[filtered["survey_id"].astype(str) == selected_survey]
    if selected_sentiments:
        filtered = filtered[filtered["sentiment"].isin(selected_sentiments)]
    if selected_actions:
        filtered = filtered[filtered["action"].isin(selected_actions)]

    filtered = filtered[
        (filtered["confidence"].fillna(0) >= min_confidence)
        & (filtered["severity"].fillna(0) >= min_severity)
    ]
    if only_risky:
        filtered = filtered[filtered["risk_flag_bool"]]

    render_kpis(filtered)
    st.info(build_summary(filtered))

    tab1, tab2, tab3 = st.tabs(["Dashboard", "Detay tablolar", "Dışa aktarım"])

    with tab1:
        render_charts(filtered)

    with tab2:
        render_tables(filtered)

    with tab3:
        render_download(filtered)
        st.dataframe(filtered.head(50), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
