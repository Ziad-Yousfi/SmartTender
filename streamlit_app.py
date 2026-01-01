"""
================================================================================
TABLEAU DE BORD STREAMLIT - APPELS D'OFFRES (AO)
Interface web pour la gestion des appels d'offres
================================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from solution import (
    AppelOffre, GestionnaireAO, AideDecision, 
    ExporteurExcel, Visualiseur
)

# Configuration de la page
st.set_page_config(
    page_title="Tableau de Bord - Appels d'Offres",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialisation de la session state
if 'gestionnaire' not in st.session_state:
    st.session_state.gestionnaire = GestionnaireAO()
    # Charger des données de démonstration
    demo_data_loaded = False

if 'aide_decision' not in st.session_state:
    st.session_state.aide_decision = AideDecision()

if 'exporteur' not in st.session_state:
    st.session_state.exporteur = ExporteurExcel("./exports_ao")

if 'visualiseur' not in st.session_state:
    st.session_state.visualiseur = Visualiseur("./graphiques_ao")

# Fonction pour charger les données de démonstration
def charger_donnees_demo():
    """Charge des données de démonstration"""
    gestionnaire = st.session_state.gestionnaire
    
    # Vérifier si déjà chargées
    if len(gestionnaire.appels_offres) > 0:
        return
    
    # Créer un premier AO
    ao1 = AppelOffre(
        reference="AO-2024-001",
        intitule="Construction d'un pont routier - Commune X",
        maitre_ouvrage="Direction des Travaux Publics"
    )
    ao1.date_limite = datetime.now() + timedelta(days=15)
    ao1.ajouter_lot(1, "Terrassements généraux", 250000)
    ao1.ajouter_lot(2, "Ouvrages en béton armé", 450000)
    ao1.ajouter_lot(3, "Chaussée et revêtements", 180000)
    ao1.ajouter_poste_cout("Béton B25", 500, 120, "m³")
    ao1.ajouter_poste_cout("Acier HA", 25000, 1.5, "kg")
    ao1.ajouter_poste_cout("Terrassements", 3000, 15, "m³")
    ao1.ajouter_poste_cout("Coffrages", 800, 45, "m²")
    ao1.ajouter_poste_cout("Enrobés", 2500, 85, "m²")
    ao1.ajouter_risque("Conditions géotechniques défavorables", "Moyen", "Élevé", "Prévoir études complémentaires")
    ao1.ajouter_risque("Délais de livraison matériaux", "Faible", "Moyen", "Anticiper les commandes")
    ao1.ajouter_risque("Intempéries période hivernale", "Élevé", "Moyen", "Adapter le planning")
    gestionnaire.ajouter_ao(ao1)
    
    # Créer un deuxième AO
    ao2 = AppelOffre(
        reference="AO-2024-002",
        intitule="Réhabilitation réseau d'assainissement",
        maitre_ouvrage="Ville Y"
    )
    ao2.date_limite = datetime.now() + timedelta(days=5)
    ao2.ajouter_lot(1, "Canalisation DN400", 320000)
    ao2.ajouter_lot(2, "Regards et ouvrages annexes", 85000)
    ao2.ajouter_poste_cout("Tuyaux PVC DN400", 1200, 180, "ml")
    ao2.ajouter_poste_cout("Regards béton", 15, 2500, "U")
    ao2.ajouter_poste_cout("Terrassements en tranchée", 2400, 25, "m³")
    ao2.ajouter_risque("Réseaux existants non répertoriés", "Élevé", "Élevé", "DICT obligatoire + détection")
    gestionnaire.ajouter_ao(ao2)
    
    # Créer un troisième AO
    ao3 = AppelOffre(
        reference="AO-2024-003",
        intitule="Aménagement place publique",
        maitre_ouvrage="Municipalité Z"
    )
    ao3.date_limite = datetime.now() + timedelta(days=30)
    ao3.ajouter_poste_cout("Pavés granit", 800, 95, "m²")
    ao3.ajouter_poste_cout("Bordures", 200, 35, "ml")
    ao3.ajouter_poste_cout("Éclairage public", 12, 3500, "U")
    ao3.ajouter_poste_cout("Mobilier urbain", 25, 1200, "U")
    gestionnaire.ajouter_ao(ao3)

# Sidebar
with st.sidebar:
    st.title("📊 Menu")
    page = st.radio(
        "Navigation",
        ["🏠 Vue d'ensemble", "➕ Nouvel AO", "📋 Liste des AO", "📈 Visualisations", "⚙️ Aide à la décision", "💾 Exports"]
    )
    
    st.divider()
    
    if st.button("🔄 Charger données de démonstration", use_container_width=True):
        charger_donnees_demo()
        st.success("Données de démonstration chargées!")
        st.rerun()
    
    if st.button("🗑️ Vider tous les AO", use_container_width=True):
        st.session_state.gestionnaire = GestionnaireAO()
        st.success("Tous les AO ont été supprimés!")
        st.rerun()

# Page principale - Vue d'ensemble
if page == "🏠 Vue d'ensemble":
    st.title("📊 Tableau de Bord - Appels d'Offres")
    st.markdown("---")
    
    gestionnaire = st.session_state.gestionnaire
    
    # Charger les données de démo si nécessaire
    if len(gestionnaire.appels_offres) == 0:
        with st.info("💡 Cliquez sur 'Charger données de démonstration' dans la sidebar pour commencer"):
            charger_donnees_demo()
            st.rerun()
    
    # Statistiques en haut
    stats = gestionnaire.calculer_statistiques()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Nombre total d'AO", stats.get("Nombre total d'AO", 0))
    
    with col2:
        montant_total = stats.get("Montant total estimé (€)", 0)
        st.metric("Montant total estimé", f"{montant_total:,.0f} €")
    
    with col3:
        ao_urgents = stats.get("AO urgents (< 7 jours)", 0)
        st.metric("AO urgents", ao_urgents, delta=None if ao_urgents == 0 else f"+{ao_urgents}")
    
    with col4:
        delai_moyen = stats.get("Délai moyen restant (jours)", 0)
        st.metric("Délai moyen restant", f"{delai_moyen:.0f} jours")
    
    st.divider()
    
    # Tableau de synthèse
    st.subheader("📋 Synthèse des Appels d'Offres")
    df_synthese = gestionnaire.generer_tableau_synthese()
    if not df_synthese.empty:
        st.dataframe(df_synthese, use_container_width=True, hide_index=True)
    else:
        st.info("Aucun appel d'offres enregistré")
    
    # AO urgents
    st.subheader("⚠️ Appels d'Offres Urgents (< 7 jours)")
    ao_urgents = gestionnaire.lister_ao_urgents(7)
    if ao_urgents:
        for ao in ao_urgents:
            jours = ao.jours_restants()
            st.warning(f"**{ao.reference}** - {ao.intitule} - ⏰ {jours} jours restants")
    else:
        st.success("✅ Aucun AO urgent")

# Page - Nouvel AO
elif page == "➕ Nouvel AO":
    st.title("➕ Créer un Nouvel Appel d'Offres")
    st.markdown("---")
    
    # Initialiser les données temporaires
    if 'lots_temp' not in st.session_state:
        st.session_state.lots_temp = []
    if 'postes_temp' not in st.session_state:
        st.session_state.postes_temp = []
    if 'risques_temp' not in st.session_state:
        st.session_state.risques_temp = []
    
    # Formulaire principal
    col1, col2 = st.columns(2)
    
    with col1:
        reference = st.text_input("Référence*", placeholder="AO-2024-001", key="form_ref")
        intitule = st.text_input("Intitulé*", placeholder="Description du projet", key="form_intitule")
        maitre_ouvrage = st.text_input("Maître d'ouvrage*", placeholder="Nom de l'organisation", key="form_mo")
    
    with col2:
        date_limite = st.date_input("Date limite", value=datetime.now() + timedelta(days=15), key="form_date")
        statut = st.selectbox("Statut", ["Nouveau", "En cours", "Finalisé", "Annulé"], key="form_statut")
    
    st.divider()
    
    # Sections pour lots, postes et risques avec boutons d'ajout
    st.subheader("📦 Lots")
    col_add_lot, _ = st.columns([1, 5])
    with col_add_lot:
        if st.button("➕ Ajouter lot", key="btn_add_lot"):
            st.session_state.lots_temp.append({
                "numero": len(st.session_state.lots_temp) + 1,
                "designation": "",
                "montant": 0.0
            })
            st.rerun()
    
    # Afficher les lots existants
    if st.session_state.lots_temp:
        for i, lot in enumerate(st.session_state.lots_temp):
            col_a, col_b, col_c, col_d = st.columns([1, 3, 2, 1])
            with col_a:
                st.text(f"N°{lot['numero']}")
            with col_b:
                lot["designation"] = st.text_input("Designation", value=lot["designation"], key=f"lot_des_{i}")
            with col_c:
                lot["montant"] = st.number_input("Montant (€)", value=float(lot["montant"]), key=f"lot_mont_{i}", min_value=0.0)
            with col_d:
                if st.button("🗑️", key=f"lot_del_{i}"):
                    st.session_state.lots_temp.pop(i)
                    st.rerun()
    
    st.divider()
    st.subheader("💰 Postes de Coûts")
    
    col_add_poste, _ = st.columns([1, 5])
    with col_add_poste:
        if st.button("➕ Ajouter poste", key="btn_add_poste"):
            st.session_state.postes_temp.append({
                "designation": "",
                "quantite": 0.0,
                "prix_unitaire": 0.0,
                "unite": "U"
            })
            st.rerun()
    
    if st.session_state.postes_temp:
        for i, poste in enumerate(st.session_state.postes_temp):
            col_a, col_b, col_c, col_d, col_e = st.columns([3, 1.5, 1.5, 1, 1])
            with col_a:
                poste["designation"] = st.text_input("Designation", value=poste["designation"], key=f"poste_des_{i}")
            with col_b:
                poste["quantite"] = st.number_input("Quantité", value=float(poste["quantite"]), key=f"poste_qty_{i}", min_value=0.0)
            with col_c:
                poste["prix_unitaire"] = st.number_input("Prix unitaire", value=float(poste["prix_unitaire"]), key=f"poste_prix_{i}", min_value=0.0)
            with col_d:
                poste["unite"] = st.text_input("Unité", value=poste["unite"], key=f"poste_unit_{i}")
            with col_e:
                total = poste["quantite"] * poste["prix_unitaire"]
                st.metric("Total", f"{total:,.0f} €", label_visibility="visible")
                if st.button("🗑️", key=f"poste_del_{i}"):
                    st.session_state.postes_temp.pop(i)
                    st.rerun()
    
    st.divider()
    st.subheader("⚠️ Risques")
    
    col_add_risk, _ = st.columns([1, 5])
    with col_add_risk:
        if st.button("➕ Ajouter risque", key="btn_add_risk"):
            st.session_state.risques_temp.append({
                "description": "",
                "probabilite": "Moyen",
                "impact": "Moyen",
                "mitigation": ""
            })
            st.rerun()
    
    if st.session_state.risques_temp:
        for i, risque in enumerate(st.session_state.risques_temp):
            with st.expander(f"Risque {i+1}", expanded=False):
                col_del, _ = st.columns([1, 10])
                with col_del:
                    if st.button("🗑️ Supprimer", key=f"risk_del_{i}"):
                        st.session_state.risques_temp.pop(i)
                        st.rerun()
                risque["description"] = st.text_input("Description", value=risque["description"], key=f"risk_desc_{i}")
                col_a, col_b = st.columns(2)
                with col_a:
                    risque["probabilite"] = st.selectbox("Probabilité", ["Faible", "Moyen", "Élevé"], 
                                      index=["Faible", "Moyen", "Élevé"].index(risque["probabilite"]), 
                                      key=f"risk_prob_{i}")
                with col_b:
                    risque["impact"] = st.selectbox("Impact", ["Faible", "Moyen", "Élevé"],
                                        index=["Faible", "Moyen", "Élevé"].index(risque["impact"]),
                                        key=f"risk_imp_{i}")
                risque["mitigation"] = st.text_area("Mesures de mitigation", value=risque["mitigation"], key=f"risk_mit_{i}")
    
    st.divider()
    
    # Bouton de soumission
    if st.button("✅ Créer l'Appel d'Offres", use_container_width=True, type="primary", key="btn_create_ao"):
        reference_val = st.session_state.get("form_ref", "")
        intitule_val = st.session_state.get("form_intitule", "")
        maitre_ouvrage_val = st.session_state.get("form_mo", "")
        date_limite_val = st.session_state.get("form_date", datetime.now() + timedelta(days=15))
        statut_val = st.session_state.get("form_statut", "Nouveau")
        
        if not reference_val or not intitule_val or not maitre_ouvrage_val:
            st.error("⚠️ Veuillez remplir tous les champs obligatoires (*)")
        else:
            try:
                # Créer l'AO
                ao = AppelOffre(reference_val, intitule_val, maitre_ouvrage_val)
                ao.date_limite = datetime.combine(date_limite_val, datetime.min.time())
                ao.statut = statut_val
                
                # Ajouter les lots
                for lot in st.session_state.lots_temp:
                    if lot.get("designation"):  # Ne pas ajouter si vide
                        ao.ajouter_lot(lot["numero"], lot["designation"], lot["montant"])
                
                # Ajouter les postes de coûts
                for poste in st.session_state.postes_temp:
                    if poste.get("designation"):  # Ne pas ajouter si vide
                        ao.ajouter_poste_cout(
                            poste["designation"],
                            poste["quantite"],
                            poste["prix_unitaire"],
                            poste["unite"]
                        )
                
                # Ajouter les risques
                for risque in st.session_state.risques_temp:
                    if risque.get("description"):  # Ne pas ajouter si vide
                        ao.ajouter_risque(
                            risque["description"],
                            risque["probabilite"],
                            risque["impact"],
                            risque["mitigation"]
                        )
                
                # Ajouter au gestionnaire
                st.session_state.gestionnaire.ajouter_ao(ao)
                
                # Nettoyer les données temporaires
                st.session_state.lots_temp = []
                st.session_state.postes_temp = []
                st.session_state.risques_temp = []
                
                st.success(f"✅ Appel d'offres '{reference_val}' créé avec succès!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Erreur lors de la création: {str(e)}")
    
    # Bouton pour vider les éléments temporaires
    if st.session_state.lots_temp or st.session_state.postes_temp or st.session_state.risques_temp:
        if st.button("🗑️ Vider tous les éléments temporaires", use_container_width=True, key="btn_clear_temp"):
            st.session_state.lots_temp = []
            st.session_state.postes_temp = []
            st.session_state.risques_temp = []
            st.rerun()

# Page - Liste des AO
elif page == "📋 Liste des AO":
    st.title("📋 Liste des Appels d'Offres")
    st.markdown("---")
    
    gestionnaire = st.session_state.gestionnaire
    
    if len(gestionnaire.appels_offres) == 0:
        st.info("Aucun appel d'offres enregistré. Créez-en un depuis le menu 'Nouvel AO'")
    else:
        ao_selectionne = st.selectbox(
            "Sélectionner un AO à visualiser",
            options=list(gestionnaire.appels_offres.keys()),
            format_func=lambda x: f"{x} - {gestionnaire.appels_offres[x].intitule}"
        )
        
        if ao_selectionne:
            ao = gestionnaire.obtenir_ao(ao_selectionne)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader(f"📄 {ao.reference}")
                st.markdown(f"**Intitulé:** {ao.intitule}")
                st.markdown(f"**Maître d'ouvrage:** {ao.maitre_ouvrage}")
                st.markdown(f"**Statut:** {ao.statut}")
                
                if ao.date_limite:
                    jours = ao.jours_restants()
                    st.markdown(f"**Date limite:** {ao.date_limite.strftime('%d/%m/%Y')} ({jours} jours restants)")
                    if jours < 7:
                        st.warning("⚠️ Cet AO est urgent!")
            
            with col2:
                montant_total = ao.calculer_montant_total()
                st.metric("Montant total estimé", f"{montant_total:,.0f} €")
                st.metric("Nombre de lots", len(ao.lots))
                st.metric("Nombre de risques", len(ao.risques))
            
            st.divider()
            
            # Tabs pour les détails
            tab1, tab2, tab3, tab4 = st.tabs(["📦 Lots", "💰 Postes de Coûts", "⚠️ Risques", "📊 Matrice de Décision"])
            
            with tab1:
                if ao.lots:
                    df_lots = pd.DataFrame(ao.lots)
                    st.dataframe(df_lots, use_container_width=True, hide_index=True)
                else:
                    st.info("Aucun lot défini")
            
            with tab2:
                if ao.postes_couts:
                    df_postes = pd.DataFrame(ao.postes_couts)
                    st.dataframe(df_postes, use_container_width=True, hide_index=True)
                    
                    # Graphique
                    if len(df_postes) > 0:
                        fig = px.bar(
                            df_postes,
                            x='designation',
                            y='cout_total',
                            title='Répartition des coûts par poste',
                            labels={'designation': 'Poste', 'cout_total': 'Coût total (€)'}
                        )
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Aucun poste de coût défini")
            
            with tab3:
                if ao.risques:
                    df_risques = pd.DataFrame(ao.risques)
                    st.dataframe(df_risques, use_container_width=True, hide_index=True)
                else:
                    st.info("Aucun risque défini")
            
            with tab4:
                aide = st.session_state.aide_decision
                matrice_text = aide.matrice_decision(ao)
                st.code(matrice_text, language=None)

# Page - Visualisations
elif page == "📈 Visualisations":
    st.title("📈 Visualisations")
    st.markdown("---")
    
    gestionnaire = st.session_state.gestionnaire
    
    if len(gestionnaire.appels_offres) == 0:
        st.info("Aucun appel d'offres enregistré. Créez-en un pour voir les visualisations")
    else:
        df_synthese = gestionnaire.generer_tableau_synthese()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Répartition des montants")
            if not df_synthese.empty and 'Montant estimé (€)' in df_synthese.columns:
                fig_pie = px.pie(
                    df_synthese,
                    values='Montant estimé (€)',
                    names='Référence',
                    title='Répartition des montants par AO'
                )
                st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            st.subheader("📅 Timeline des délais")
            if not df_synthese.empty and 'Jours restants' in df_synthese.columns:
                # Colorer selon l'urgence
                colors = ['red' if j < 7 else 'orange' if j < 14 else 'green' 
                         for j in df_synthese['Jours restants']]
                
                fig_bar = px.bar(
                    df_synthese,
                    x='Référence',
                    y='Jours restants',
                    title='Délais restants par AO',
                    color='Jours restants',
                    color_continuous_scale=['red', 'orange', 'green']
                )
                fig_bar.add_hline(y=7, line_dash="dash", line_color="red", 
                                annotation_text="Seuil urgence (7j)")
                st.plotly_chart(fig_bar, use_container_width=True)
        
        # Matrice des risques
        st.subheader("⚠️ Matrice des Risques")
        ao_selectionne = st.selectbox(
            "Sélectionner un AO pour la matrice des risques",
            options=list(gestionnaire.appels_offres.keys()),
            format_func=lambda x: f"{x} - {gestionnaire.appels_offres[x].intitule}"
        )
        
        if ao_selectionne:
            ao = gestionnaire.obtenir_ao(ao_selectionne)
            if ao.risques:
                # Créer la matrice avec plotly
                proba_map = {"Faible": 1, "Moyen": 2, "Élevé": 3}
                impact_map = {"Faible": 1, "Moyen": 2, "Élevé": 3}
                
                fig = go.Figure()
                
                # Zones de couleur
                fig.add_shape(type="rect", x0=0, y0=0, x1=2, y1=2, fillcolor="lightgreen", 
                            layer="below", line_width=0)
                fig.add_shape(type="rect", x0=0, y0=2, x1=3, y1=3, fillcolor="lightcoral", 
                            layer="below", line_width=0)
                fig.add_shape(type="rect", x0=2, y0=0, x1=3, y1=3, fillcolor="lightsalmon", 
                            layer="below", line_width=0)
                
                # Points des risques
                for i, risque in enumerate(ao.risques):
                    x = proba_map.get(risque["probabilite"], 2)
                    y = impact_map.get(risque["impact"], 2)
                    fig.add_trace(go.Scatter(
                        x=[x],
                        y=[y],
                        mode='markers+text',
                        marker=dict(size=15, color='darkred', line=dict(width=2, color='black')),
                        text=[f"R{i+1}"],
                        textposition="middle center",
                        name=f"R{i+1}: {risque['description'][:30]}..."
                    ))
                
                fig.update_xaxes(title="Probabilité", range=[0, 4], 
                               tickmode='array', tickvals=[1, 2, 3], 
                               ticktext=['Faible', 'Moyen', 'Élevé'])
                fig.update_yaxes(title="Impact", range=[0, 4],
                               tickmode='array', tickvals=[1, 2, 3],
                               ticktext=['Faible', 'Moyen', 'Élevé'])
                fig.update_layout(
                    title=f'Matrice des Risques - {ao.reference}',
                    showlegend=True,
                    height=600
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Légende des risques
                with st.expander("📝 Détails des risques"):
                    for i, risque in enumerate(ao.risques):
                        st.markdown(f"**R{i+1}:** {risque['description']}")
                        st.markdown(f"- Probabilité: {risque['probabilite']}, Impact: {risque['impact']}")
                        st.markdown(f"- Criticité: {risque['criticite']}")
                        if risque['mitigation']:
                            st.markdown(f"- Mitigation: {risque['mitigation']}")
                        st.divider()
            else:
                st.info("Aucun risque défini pour cet AO")

# Page - Aide à la décision
elif page == "⚙️ Aide à la décision":
    st.title("⚙️ Aide à la Décision")
    st.markdown("---")
    
    gestionnaire = st.session_state.gestionnaire
    
    if len(gestionnaire.appels_offres) == 0:
        st.info("Aucun appel d'offres enregistré")
    else:
        ao_selectionne = st.selectbox(
            "Sélectionner un AO à évaluer",
            options=list(gestionnaire.appels_offres.keys()),
            format_func=lambda x: f"{x} - {gestionnaire.appels_offres[x].intitule}"
        )
        
        if ao_selectionne:
            ao = gestionnaire.obtenir_ao(ao_selectionne)
            aide = st.session_state.aide_decision
            
            st.subheader(f"Évaluation: {ao.reference}")
            st.markdown(f"**{ao.intitule}**")
            
            st.divider()
            
            # Formulaire d'évaluation
            with st.form("evaluation_form"):
                st.markdown("### Notes d'évaluation (1-10)")
                
                notes = {}
                col1, col2 = st.columns(2)
                
                with col1:
                    notes['rentabilite'] = st.slider("Rentabilité estimée", 1, 10, 5)
                    notes['charge_travail'] = st.slider("Charge de travail disponible", 1, 10, 5)
                    notes['competence_tech'] = st.slider("Compétences techniques", 1, 10, 5)
                
                with col2:
                    notes['concurrence'] = st.slider("Niveau de concurrence", 1, 10, 5)
                    notes['risques'] = st.slider("Niveau de risques", 1, 10, 5)
                    notes['relation_client'] = st.slider("Relation avec le client", 1, 10, 5)
                
                submitted = st.form_submit_button("📊 Évaluer", use_container_width=True, type="primary")
                
                if submitted:
                    evaluation = aide.evaluer_ao(ao, notes)
                    
                    # Afficher le résultat
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Score Global", f"{evaluation['score_global']}/10")
                    with col2:
                        # Colorer selon la recommandation
                        couleur_bg = {
                            "green": "🟢",
                            "yellow": "🟡",
                            "orange": "🟠",
                            "red": "🔴"
                        }.get(evaluation['couleur'], "⚪")
                        st.markdown(f"### {couleur_bg} {evaluation['recommandation']}")
                    with col3:
                        st.metric("Référence", evaluation['reference_ao'])
                    
                    st.divider()
                    
                    # Détails de l'évaluation
                    st.subheader("📋 Détail de l'évaluation")
                    st.dataframe(evaluation['details'], use_container_width=True, hide_index=True)
                    
                    # Graphique radar
                    fig = go.Figure()
                    
                    criteres_labels = [evaluation['details'].iloc[i]['Critère'] 
                                     for i in range(len(evaluation['details']))]
                    notes_values = [evaluation['details'].iloc[i]['Note (1-10)'] 
                                  for i in range(len(evaluation['details']))]
                    
                    fig.add_trace(go.Scatterpolar(
                        r=notes_values,
                        theta=criteres_labels,
                        fill='toself',
                        name='Évaluation'
                    ))
                    
                    fig.update_layout(
                        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                        showlegend=True,
                        title="Profil d'évaluation (Radar)"
                    )
                    st.plotly_chart(fig, use_container_width=True)

# Page - Exports
elif page == "💾 Exports":
    st.title("💾 Exports")
    st.markdown("---")
    
    gestionnaire = st.session_state.gestionnaire
    exporteur = st.session_state.exporteur
    
    if len(gestionnaire.appels_offres) == 0:
        st.info("Aucun appel d'offres enregistré")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Export de synthèse")
            st.markdown("Exporte tous les AO avec leurs statistiques")
            if st.button("📥 Exporter la synthèse Excel", use_container_width=True, type="primary"):
                try:
                    chemin = exporteur.exporter_synthese_ao(gestionnaire)
                    st.success(f"✅ Export réussi: {chemin}")
                    with open(chemin, 'rb') as f:
                        st.download_button(
                            label="⬇️ Télécharger le fichier Excel",
                            data=f.read(),
                            file_name="Synthese_AO.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                except Exception as e:
                    st.error(f"❌ Erreur lors de l'export: {str(e)}")
        
        with col2:
            st.subheader("📄 Export détaillé")
            ao_selectionne = st.selectbox(
                "Sélectionner un AO à exporter",
                options=list(gestionnaire.appels_offres.keys()),
                format_func=lambda x: f"{x} - {gestionnaire.appels_offres[x].intitule}"
            )
            if st.button("📥 Exporter le détail Excel", use_container_width=True, type="primary"):
                if ao_selectionne:
                    try:
                        ao = gestionnaire.obtenir_ao(ao_selectionne)
                        chemin = exporteur.exporter_detail_ao(ao)
                        st.success(f"✅ Export réussi: {chemin}")
                        with open(chemin, 'rb') as f:
                            st.download_button(
                                label="⬇️ Télécharger le fichier Excel",
                                data=f.read(),
                                file_name=f"Detail_AO_{ao.reference}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'export: {str(e)}")

