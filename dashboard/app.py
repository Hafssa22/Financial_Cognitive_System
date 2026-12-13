
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
from neo4j_queries import QUERIES
from neo4j_utils import (
    execute_cypher,
    get_graph_statistics,
    get_node_statistics,
    get_relationship_statistics,
    get_graph_edges
)



# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Financial Cognitive System",
    page_icon="📈",
    layout="wide"
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

st.title("📈 Financial Cognitive System")
st.caption("Analyse financière intelligente — Apple Inc. (AAPL)")

# ==========================================
# 2. CHARGEMENT DES DONNÉES
# ==========================================

@st.cache_data
def load_data():

    financial = pd.read_csv(
        DATA_DIR / "stock_AAPL_prepared.csv"
    )

    predictions = pd.read_csv(
        DATA_DIR / "predictions.csv"
    )

    financial["Date"] = pd.to_datetime(
        financial["Date"], errors="coerce"
    )

    predictions["Date"] = pd.to_datetime(
        predictions["Date"], errors="coerce"
    )

    predictions["Target_Date"] = pd.to_datetime(
        predictions["Target_Date"], errors="coerce"
    )

    financial = financial.dropna(subset=["Date"])
    predictions = predictions.dropna(
        subset=["Target_Date", "Target_Next_Return",
                "Predicted_Return"]
    )

    return financial, predictions


try:
    df, predictions = load_data()
except Exception as e:
    st.error(f"Erreur lors du chargement des données : {e}")
    st.stop()


# ==========================================
# 3. NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard financier",
        "Analyse des indicateurs",
        "Résultats prédictifs",
        "Graphe de connaissances"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("Projet universitaire — Cognitive Computing")


# ==========================================
# 4. DASHBOARD FINANCIER
# ==========================================

if page == "Dashboard financier":

    st.header("Dashboard financier")

    st.write(
        "Présentation de l'évolution financière "
        "d'Apple sur la période sélectionnée."
    )

    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()

    date_range = st.sidebar.date_input(
        "Sélectionner la période",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered = df[
            (df["Date"].dt.date >= start_date) &
            (df["Date"].dt.date <= end_date)
        ].copy()

    else:
        filtered = df.copy()

    if filtered.empty:
        st.warning("Aucune donnée disponible pour cette période.")

    else:

        last_close = filtered["Close"].iloc[-1]
        first_close = filtered["Close"].iloc[0]
        variation = (
            (last_close - first_close) / first_close
        ) * 100

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Dernier prix de clôture",
            f"${last_close:.2f}"
        )

        col2.metric(
            "Variation sur la période",
            f"{variation:.2f}%"
        )

        col3.metric(
            "Volume moyen",
            f"{filtered['Volume'].mean():,.0f}"
        )

        st.subheader("Évolution du prix de clôture")

        fig_price = px.line(
            filtered,
            x="Date",
            y="Close",
            title="Prix de clôture AAPL",
            labels={"Close": "Prix ($)", "Date": "Date"}
        )

        st.plotly_chart(fig_price, use_container_width=True)

        st.subheader("Volume des transactions")

        fig_volume = px.bar(
            filtered,
            x="Date",
            y="Volume",
            title="Volume quotidien des transactions",
            labels={"Volume": "Volume", "Date": "Date"}
        )

        st.plotly_chart(fig_volume, use_container_width=True)


# ==========================================
# 5. ANALYSE DES INDICATEURS
# ==========================================

elif page == "Analyse des indicateurs":

    st.header("Analyse des indicateurs techniques")

    st.write(
        "Étude des moyennes mobiles, du RSI et de la volatilité."
    )

    indicators = [
        "Close",
        "SMA_7",
        "SMA_20",
        "RSI_14",
        "Volatility_20"
    ]

    selected = st.multiselect(
        "Choisir les indicateurs à afficher",
        indicators,
        default=["Close", "SMA_7", "SMA_20"]
    )

    if selected:

        fig = px.line(
            df,
            x="Date",
            y=selected,
            title="Évolution des indicateurs"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Sélectionnez au moins un indicateur.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("RSI — Relative Strength Index")

        fig_rsi = px.line(
            df,
            x="Date",
            y="RSI_14",
            title="RSI sur 14 périodes"
        )

        fig_rsi.add_hline(
            y=70, line_dash="dash",
            annotation_text="Surachat (70)"
        )

        fig_rsi.add_hline(
            y=30, line_dash="dash",
            annotation_text="Survente (30)"
        )

        st.plotly_chart(fig_rsi, use_container_width=True)

    with col2:
        st.subheader("Volatilité")

        fig_vol = px.line(
            df,
            x="Date",
            y="Volatility_20",
            title="Volatilité sur 20 périodes"
        )

        st.plotly_chart(fig_vol, use_container_width=True)


# ==========================================
# 6. RÉSULTATS PRÉDICTIFS
# ==========================================

elif page == "Résultats prédictifs":

    st.header("Évaluation des modèles prédictifs")

    st.write(
        "Comparaison des rendements réels et prédits "
        "par les modèles disponibles."
    )

    models = sorted(
        predictions["Model"].dropna().unique().tolist()
    )

    selected_model = st.selectbox(
        "Sélectionner un modèle",
        models
    )

    splits = sorted(
        predictions["Split"].dropna().unique().tolist()
    )

    selected_split = st.selectbox(
        "Sélectionner un ensemble",
        splits
    )

    pred_filtered = predictions[
        (predictions["Model"] == selected_model) &
        (predictions["Split"] == selected_split)
    ].sort_values("Target_Date")

    if pred_filtered.empty:

        st.warning("Aucune prédiction disponible.")

    else:

        actual = pred_filtered["Target_Next_Return"]
        predicted = pred_filtered["Predicted_Return"]

        mae = np.mean(np.abs(actual - predicted))
        rmse = np.sqrt(np.mean((actual - predicted) ** 2))

        col1, col2, col3 = st.columns(3)

        col1.metric("Modèle", selected_model)
        col2.metric("MAE", f"{mae:.6f}")
        col3.metric("RMSE", f"{rmse:.6f}")

        fig_pred = px.line(
            pred_filtered,
            x="Target_Date",
            y=["Target_Next_Return", "Predicted_Return"],
            title="Rendements réels vs prédits",
            labels={
                "value": "Rendement",
                "Target_Date": "Date",
                "variable": "Série"
            }
        )

        st.plotly_chart(
            fig_pred,
            use_container_width=True
        )

        st.subheader("Données des prédictions")

        st.dataframe(
            pred_filtered,
            use_container_width=True
        )



# ==========================================
# 7. GRAPHE DE CONNAISSANCES
# ==========================================

elif page == "Graphe de connaissances":

    st.header("Graphe de connaissances financier")

    st.write(
        "Exploration interactive du graphe Neo4j "
        "et analyse des relations financières."
    )


    # ------------------------------------------
    # 7.1 STATISTIQUES DU GRAPHE
    # ------------------------------------------

    st.subheader("Statistiques globales du graphe")

    try:
        stats = get_graph_statistics()

        col1, col2 = st.columns(2)

        col1.metric(
            "Nombre de nœuds",
            f"{stats['nodes']:,}"
        )

        col2.metric(
            "Nombre de relations",
            f"{stats['relationships']:,}"
        )

    except Exception as e:
        st.error(f"Erreur de connexion Neo4j : {e}")
        st.stop()

    # ------------------------------------------
    # 7.1.1 REPARTITION DES NOEUDS ET RELATIONS
    # ------------------------------------------

    st.divider()

    st.subheader("Répartition des éléments du graphe")

    try:
        nodes_df = get_node_statistics()
        relations_df = get_relationship_statistics()

        col1, col2 = st.columns(2)

        # Graphique des nœuds
        with col1:
            st.markdown("#### Nœuds par catégorie")

            fig_nodes = px.pie(
                nodes_df,
                names="Type",
                values="Nombre",
                title="Répartition des nœuds",
                hole=0.4
            )

            st.plotly_chart(
                fig_nodes,
                use_container_width=True
            )

        # Graphique des relations
        with col2:
            st.markdown("#### Relations par catégorie")

            fig_relations = px.bar(
                relations_df,
                x="Relation",
                y="Nombre",
                title="Nombre de relations par type",
                text="Nombre"
            )

            fig_relations.update_layout(
                xaxis_title="Type de relation",
                yaxis_title="Nombre",
                xaxis_tickangle=-35
            )

            st.plotly_chart(
                fig_relations,
                use_container_width=True
            )

        # Tableaux détaillés
        with st.expander("Afficher les données détaillées"):

            st.write("Détail des nœuds")

            st.dataframe(
                nodes_df,
                use_container_width=True,
                hide_index=True
            )

            st.write("Détail des relations")

            st.dataframe(
                relations_df,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:
        st.error(
            f"Erreur lors de la visualisation : {e}"
        )

    st.divider()


    # ------------------------------------------
    # 7.2 STRUCTURE DU GRAPHE
    # ------------------------------------------

    st.subheader("Structure du graphe")

    image_path = (
        PROJECT_DIR
        / "knowledge_graph"
        / "screenshots"
        / "Phase5"
        / "complete_knowledge_graph.png"
    )

    if image_path.exists():
        st.image(
            str(image_path),
            caption="Graphe de connaissances financier",
            use_container_width=True
        )
    else:
        st.warning("Image du graphe introuvable.")

    st.divider()

    # ------------------------------------------
    # 7.2.1 GRAPHE INTERACTIF NEO4J
    # ------------------------------------------

    st.divider()

    st.subheader("Exploration interactive du réseau")

    st.write(
        "Visualisation des relations entre l'entreprise, "
        "les séances boursières, les prédictions et les modèles."
    )

    try:
        edges_df = get_graph_edges()

        if not edges_df.empty:

            # Construire la liste des noeuds uniques
            nodes_df = pd.concat([
                edges_df[
                    ["source_id", "source", "source_type"]
                ].rename(columns={
                    "source_id": "id",
                    "source": "label",
                    "source_type": "type"
                }),

                edges_df[
                    ["target_id", "target", "target_type"]
                ].rename(columns={
                    "target_id": "id",
                    "target": "label",
                    "target_type": "type"
                })
            ]).drop_duplicates(subset="id")

            # Positionner les noeuds par catégorie
            positions_x = {
                "Company": 0,
                "Sector": 1,
                "Market": 1,
                "TradingSession": 2,
                "Prediction": 3,
                "PredictionModel": 4
            }

            nodes_df["x"] = nodes_df["type"].map(positions_x)

            nodes_df["y"] = 0.0

            for node_type in nodes_df["type"].unique():

                mask = nodes_df["type"] == node_type
                count = mask.sum()

                nodes_df.loc[mask, "y"] = np.linspace(
                    1, -1, count
                ) if count > 1 else 0

            # Associer les coordonnées aux relations
            coordinates = nodes_df.set_index("id")[["x", "y"]]

            edges_plot = edges_df.copy()

            edges_plot["x0"] = edges_plot["source_id"].map(
                coordinates["x"]
            )
            edges_plot["y0"] = edges_plot["source_id"].map(
                coordinates["y"]
            )
            edges_plot["x1"] = edges_plot["target_id"].map(
                coordinates["x"]
            )
            edges_plot["y1"] = edges_plot["target_id"].map(
                coordinates["y"]
            )

            fig_graph = go.Figure()

            # Tracer les relations
            for _, edge in edges_plot.iterrows():

                fig_graph.add_trace(
                    go.Scatter(
                        x=[edge["x0"], edge["x1"]],
                        y=[edge["y0"], edge["y1"]],
                        mode="lines",
                        line=dict(width=1.5),
                        hovertemplate=(
                            f"{edge['relation']}<extra></extra>"
                        ),
                        showlegend=False
                    )
                )

            # Tracer les noeuds
            fig_graph.add_trace(
                go.Scatter(
                    x=nodes_df["x"],
                    y=nodes_df["y"],
                    mode="markers+text",
                    text=nodes_df["label"].astype(str),
                    textposition="top center",
                    customdata=nodes_df["type"],
                    marker=dict(
                        size=18,
                        line=dict(width=1)
                    ),
                    hovertemplate=(
                        "<b>%{text}</b><br>"
                        "Type : %{customdata}"
                        "<extra></extra>"
                    ),
                    name="Entités"
                )
            )

            fig_graph.update_layout(
                title="Réseau de connaissances AAPL",
                showlegend=False,
                height=650,
                xaxis=dict(
                    visible=False,
                    range=[-0.5, 4.5]
                ),
                yaxis=dict(
                    visible=False,
                    range=[-1.5, 1.5]
                ),
                hovermode="closest"
            )

            st.plotly_chart(
                fig_graph,
                use_container_width=True
            )

            st.caption(
                f"Visualisation de {len(nodes_df)} nœuds "
                f"et {len(edges_df)} relations sélectionnées. "
                "Survolez les éléments pour consulter leurs informations."
            )

        else:
            st.warning("Aucune relation disponible.")

    except Exception as e:
        st.error(
            f"Erreur lors de la création du graphe : {e}"
        )


    # ------------------------------------------
    # 7.3 EXPLORATION DES REQUÊTES CYPHER
    # ------------------------------------------

    st.subheader("Exploration des requêtes Cypher")

    selected_query = st.selectbox(
        "Sélectionner une analyse",
        list(QUERIES.keys())
    )

    if st.button("Exécuter la requête", type="primary"):

        try:
            with st.spinner("Exécution de la requête Neo4j..."):

                result_df = execute_cypher(
                    QUERIES[selected_query]
                )

            st.success("Requête exécutée avec succès.")

            st.write(
                f"Nombre de résultats : **{len(result_df)}**"
            )

            if not result_df.empty:

                st.dataframe(
                    result_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("Aucun résultat trouvé pour cette analyse.")

        except Exception as e:
            st.error(f"Erreur lors de l'exécution Cypher : {e}")

    st.divider()

    # ------------------------------------------
    # 7.4 RESULTATS DE LA PHASE 6
    # ------------------------------------------

    st.subheader("Performance des modèles — Phase 6")

    performance_path = (
        PROJECT_DIR
        / "knowledge_graph"
        / "screenshots"
        / "Phase6"
        / "Q06_model_performance.png"
    )

    if performance_path.exists():
        st.image(
            str(performance_path),
            caption="Performance comparative des modèles prédictifs",
            use_container_width=True
        )
    else:
        st.warning("Capture des performances introuvable.")


# ==========================================
# 8. PIED DE PAGE
# ==========================================

st.sidebar.markdown("---")
st.sidebar.caption("Financial Cognitive System | Phase 7")
