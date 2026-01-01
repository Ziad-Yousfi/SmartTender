"""
================================================================================
TABLEAU DE BORD AUTOMATISÉ - APPELS D'OFFRES (AO)
Digitalisation de la phase d'appel d'offres en travaux publics
================================================================================
Auteur: [Votre nom]
Objectif: Automatiser, fiabiliser et centraliser le suivi des coûts, 
          délais et risques lors des appels d'offres.
================================================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
from pathlib import Path

# Configuration pour les graphiques (optionnel - matplotlib)
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    MATPLOTLIB_DISPONIBLE = True
except ImportError:
    MATPLOTLIB_DISPONIBLE = False
    print("⚠️ matplotlib non installé. Les graphiques ne seront pas disponibles.")
    print("   Installer avec: pip install matplotlib")

# Configuration pour Excel avancé (optionnel - openpyxl)
try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils.dataframe import dataframe_to_rows
    from openpyxl.chart import BarChart, PieChart, Reference
    OPENPYXL_DISPONIBLE = True
except ImportError:
    OPENPYXL_DISPONIBLE = False
    print("⚠️ openpyxl non installé. Export Excel avancé non disponible.")
    print("   Installer avec: pip install openpyxl")


# ==============================================================================
# 1. STRUCTURE DE DONNÉES - MODÈLE APPEL D'OFFRES
# ==============================================================================

class AppelOffre:
    """
    Classe représentant un Appel d'Offres avec toutes ses caractéristiques.
    """
    
    def __init__(self, reference: str, intitule: str, maitre_ouvrage: str):
        self.reference = reference
        self.intitule = intitule
        self.maitre_ouvrage = maitre_ouvrage
        self.date_reception = datetime.now()
        self.date_limite = None
        self.montant_estime = 0.0
        self.lots = []
        self.postes_couts = []
        self.risques = []
        self.statut = "Nouveau"
        self.services_impliques = []
        self.commentaires = []
        
    def ajouter_lot(self, numero: int, designation: str, montant: float):
        """Ajoute un lot au marché"""
        self.lots.append({
            "numero": numero,
            "designation": designation,
            "montant_estime": montant,
            "responsable": None
        })
        
    def ajouter_poste_cout(self, designation: str, quantite: float, 
                           prix_unitaire: float, unite: str = "U"):
        """Ajoute un poste de coût au détail estimatif"""
        cout_total = quantite * prix_unitaire
        self.postes_couts.append({
            "designation": designation,
            "quantite": quantite,
            "unite": unite,
            "prix_unitaire": prix_unitaire,
            "cout_total": cout_total
        })
        
    def ajouter_risque(self, description: str, probabilite: str, 
                       impact: str, mitigation: str = ""):
        """
        Ajoute un risque identifié
        probabilite: Faible, Moyen, Élevé
        impact: Faible, Moyen, Élevé
        """
        score_proba = {"Faible": 1, "Moyen": 2, "Élevé": 3}.get(probabilite, 1)
        score_impact = {"Faible": 1, "Moyen": 2, "Élevé": 3}.get(impact, 1)
        score_global = score_proba * score_impact
        
        self.risques.append({
            "description": description,
            "probabilite": probabilite,
            "impact": impact,
            "score": score_global,
            "mitigation": mitigation,
            "criticite": "Critique" if score_global >= 6 else "Modéré" if score_global >= 3 else "Acceptable"
        })
        
    def calculer_montant_total(self) -> float:
        """Calcule le montant total estimé"""
        return sum(p["cout_total"] for p in self.postes_couts)
    
    def jours_restants(self) -> int:
        """Calcule le nombre de jours restants avant la date limite"""
        if self.date_limite:
            delta = self.date_limite - datetime.now()
            return max(0, delta.days)
        return -1
    
    def to_dict(self) -> dict:
        """Convertit l'AO en dictionnaire pour export"""
        return {
            "Référence": self.reference,
            "Intitulé": self.intitule,
            "Maître d'ouvrage": self.maitre_ouvrage,
            "Date réception": self.date_reception.strftime("%d/%m/%Y"),
            "Date limite": self.date_limite.strftime("%d/%m/%Y") if self.date_limite else "Non définie",
            "Jours restants": self.jours_restants(),
            "Montant estimé (€)": self.calculer_montant_total(),
            "Nombre de lots": len(self.lots),
            "Nombre de risques": len(self.risques),
            "Statut": self.statut
        }


# ==============================================================================
# 2. GESTIONNAIRE D'APPELS D'OFFRES
# ==============================================================================

class GestionnaireAO:
    """
    Gestionnaire centralisé pour tous les appels d'offres.
    Permet la coordination interservices.
    """
    
    def __init__(self):
        self.appels_offres = {}
        self.services = [
            "Direction Technique",
            "Service Études de Prix",
            "Service Travaux",
            "Service Achats",
            "Service Juridique",
            "Direction Générale"
        ]
        
    def ajouter_ao(self, ao: AppelOffre):
        """Ajoute un nouvel appel d'offres"""
        self.appels_offres[ao.reference] = ao
        print(f"✅ AO '{ao.reference}' ajouté avec succès")
        
    def obtenir_ao(self, reference: str) -> AppelOffre:
        """Récupère un AO par sa référence"""
        return self.appels_offres.get(reference)
    
    def lister_ao_urgents(self, seuil_jours: int = 7) -> list:
        """Liste les AO avec moins de X jours avant la date limite"""
        urgents = []
        for ao in self.appels_offres.values():
            jours = ao.jours_restants()
            if 0 <= jours <= seuil_jours:
                urgents.append(ao)
        return sorted(urgents, key=lambda x: x.jours_restants())
    
    def generer_tableau_synthese(self) -> pd.DataFrame:
        """Génère un tableau de synthèse de tous les AO"""
        if not self.appels_offres:
            return pd.DataFrame()
        
        data = [ao.to_dict() for ao in self.appels_offres.values()]
        df = pd.DataFrame(data)
        return df
    
    def analyser_risques_globaux(self) -> pd.DataFrame:
        """Analyse consolidée des risques de tous les AO"""
        risques_data = []
        for ao in self.appels_offres.values():
            for risque in ao.risques:
                risques_data.append({
                    "Référence AO": ao.reference,
                    "Intitulé AO": ao.intitule,
                    **risque
                })
        
        if not risques_data:
            return pd.DataFrame()
        
        return pd.DataFrame(risques_data)
    
    def calculer_statistiques(self) -> dict:
        """Calcule les statistiques globales"""
        if not self.appels_offres:
            return {}
        
        montants = [ao.calculer_montant_total() for ao in self.appels_offres.values()]
        jours_restants = [ao.jours_restants() for ao in self.appels_offres.values() if ao.jours_restants() >= 0]
        
        return {
            "Nombre total d'AO": len(self.appels_offres),
            "Montant total estimé (€)": sum(montants),
            "Montant moyen (€)": np.mean(montants) if montants else 0,
            "AO urgents (< 7 jours)": len(self.lister_ao_urgents(7)),
            "Délai moyen restant (jours)": np.mean(jours_restants) if jours_restants else 0
        }


# ==============================================================================
# 3. MODULE D'AIDE À LA DÉCISION
# ==============================================================================

class AideDecision:
    """
    Module d'aide à la décision pour l'analyse des appels d'offres.
    Utilise des critères pondérés pour évaluer l'opportunité de soumissionner.
    """
    
    def __init__(self):
        # Critères de décision avec pondérations par défaut
        self.criteres = {
            "rentabilite": {"poids": 0.25, "description": "Rentabilité estimée"},
            "charge_travail": {"poids": 0.20, "description": "Charge de travail disponible"},
            "competence_tech": {"poids": 0.20, "description": "Compétences techniques"},
            "concurrence": {"poids": 0.15, "description": "Niveau de concurrence"},
            "risques": {"poids": 0.10, "description": "Niveau de risques"},
            "relation_client": {"poids": 0.10, "description": "Relation avec le client"}
        }
        
    def evaluer_ao(self, ao: AppelOffre, notes: dict) -> dict:
        """
        Évalue un AO selon les critères pondérés.
        
        Args:
            ao: L'appel d'offres à évaluer
            notes: Dict avec les notes (1-10) pour chaque critère
                   Ex: {"rentabilite": 8, "charge_travail": 6, ...}
        
        Returns:
            Résultat de l'évaluation avec score global et recommandation
        """
        score_pondere = 0
        details = []
        
        for critere, config in self.criteres.items():
            note = notes.get(critere, 5)  # Note par défaut: 5
            contribution = note * config["poids"]
            score_pondere += contribution
            details.append({
                "Critère": config["description"],
                "Note (1-10)": note,
                "Poids": f"{config['poids']*100:.0f}%",
                "Contribution": round(contribution, 2)
            })
        
        # Déterminer la recommandation
        if score_pondere >= 7.5:
            recommandation = "🟢 FORTEMENT RECOMMANDÉ"
            couleur = "green"
        elif score_pondere >= 5.5:
            recommandation = "🟡 À CONSIDÉRER"
            couleur = "yellow"
        elif score_pondere >= 4:
            recommandation = "🟠 PRUDENCE RECOMMANDÉE"
            couleur = "orange"
        else:
            recommandation = "🔴 NON RECOMMANDÉ"
            couleur = "red"
            
        return {
            "reference_ao": ao.reference,
            "intitule_ao": ao.intitule,
            "score_global": round(score_pondere, 2),
            "recommandation": recommandation,
            "couleur": couleur,
            "details": pd.DataFrame(details)
        }
    
    def comparer_ao(self, evaluations: list) -> pd.DataFrame:
        """Compare plusieurs évaluations d'AO"""
        comparaison = []
        for eval in evaluations:
            comparaison.append({
                "Référence": eval["reference_ao"],
                "Intitulé": eval["intitule_ao"],
                "Score Global": eval["score_global"],
                "Recommandation": eval["recommandation"]
            })
        
        df = pd.DataFrame(comparaison)
        return df.sort_values("Score Global", ascending=False)
    
    def matrice_decision(self, ao: AppelOffre) -> str:
        """
        Génère une matrice de décision textuelle pour un AO.
        """
        montant = ao.calculer_montant_total()
        jours = ao.jours_restants()
        nb_risques_critiques = len([r for r in ao.risques if r["criticite"] == "Critique"])
        
        analyse = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                        MATRICE DE DÉCISION - AO                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ Référence: {ao.reference:<67}║
║ Intitulé: {ao.intitule[:67]:<67}║
╠══════════════════════════════════════════════════════════════════════════════╣
║ INDICATEURS CLÉS                                                             ║
╠─────────────────────────────────────────────────────────────────────────────╣
║  • Montant estimé: {montant:>15,.2f} €                                        ║
║  • Jours restants: {jours:>15} jours                                          ║
║  • Risques critiques: {nb_risques_critiques:>12}                                               ║
║  • Nombre de lots: {len(ao.lots):>15}                                               ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ ALERTES                                                                      ║
"""
        if jours < 7:
            analyse += "║  ⚠️  URGENT: Moins de 7 jours avant la date limite!                         ║\n"
        if nb_risques_critiques > 0:
            analyse += f"║  ⚠️  RISQUES: {nb_risques_critiques} risque(s) critique(s) identifié(s)                              ║\n"
        if montant > 1000000:
            analyse += "║  ⚠️  MONTANT: Projet de grande envergure (> 1M€)                             ║\n"
            
        analyse += "╚══════════════════════════════════════════════════════════════════════════════╝"
        
        return analyse


# ==============================================================================
# 4. MODULE D'EXPORT EXCEL
# ==============================================================================

class ExporteurExcel:
    """
    Module d'export vers Excel avec mise en forme professionnelle.
    """
    
    def __init__(self, chemin_base: str = "."):
        self.chemin_base = Path(chemin_base)
        self.chemin_base.mkdir(parents=True, exist_ok=True)
        
    def exporter_synthese_ao(self, gestionnaire: GestionnaireAO, 
                             nom_fichier: str = "Synthese_AO.xlsx"):
        """Exporte la synthèse des AO vers Excel"""
        chemin_complet = self.chemin_base / nom_fichier
        
        # Créer le writer Excel
        with pd.ExcelWriter(chemin_complet, engine='openpyxl' if OPENPYXL_DISPONIBLE else 'xlsxwriter') as writer:
            
            # Feuille 1: Synthèse
            df_synthese = gestionnaire.generer_tableau_synthese()
            if not df_synthese.empty:
                df_synthese.to_excel(writer, sheet_name='Synthèse', index=False)
            
            # Feuille 2: Risques
            df_risques = gestionnaire.analyser_risques_globaux()
            if not df_risques.empty:
                df_risques.to_excel(writer, sheet_name='Analyse Risques', index=False)
            
            # Feuille 3: Statistiques
            stats = gestionnaire.calculer_statistiques()
            if stats:
                df_stats = pd.DataFrame([stats]).T
                df_stats.columns = ['Valeur']
                df_stats.to_excel(writer, sheet_name='Statistiques')
        
        print(f"✅ Export réussi: {chemin_complet}")
        return str(chemin_complet)
    
    def exporter_detail_ao(self, ao: AppelOffre, 
                           nom_fichier: str = None):
        """Exporte le détail d'un AO spécifique"""
        if nom_fichier is None:
            nom_fichier = f"Detail_AO_{ao.reference}.xlsx"
        
        chemin_complet = self.chemin_base / nom_fichier
        
        with pd.ExcelWriter(chemin_complet, engine='openpyxl' if OPENPYXL_DISPONIBLE else 'xlsxwriter') as writer:
            
            # Feuille 1: Informations générales
            df_info = pd.DataFrame([ao.to_dict()]).T
            df_info.columns = ['Valeur']
            df_info.to_excel(writer, sheet_name='Informations')
            
            # Feuille 2: Détail estimatif
            if ao.postes_couts:
                df_couts = pd.DataFrame(ao.postes_couts)
                df_couts.to_excel(writer, sheet_name='Détail Estimatif', index=False)
            
            # Feuille 3: Lots
            if ao.lots:
                df_lots = pd.DataFrame(ao.lots)
                df_lots.to_excel(writer, sheet_name='Lots', index=False)
            
            # Feuille 4: Risques
            if ao.risques:
                df_risques = pd.DataFrame(ao.risques)
                df_risques.to_excel(writer, sheet_name='Risques', index=False)
        
        print(f"✅ Export réussi: {chemin_complet}")
        return str(chemin_complet)


# ==============================================================================
# 5. MODULE DE VISUALISATION
# ==============================================================================

class Visualiseur:
    """
    Module de visualisation pour les analyses graphiques.
    """
    
    def __init__(self, dossier_sortie: str = "./graphiques"):
        self.dossier_sortie = Path(dossier_sortie)
        self.dossier_sortie.mkdir(parents=True, exist_ok=True)
        
        # Style des graphiques
        if MATPLOTLIB_DISPONIBLE:
            plt.style.use('seaborn-v0_8-whitegrid')
            
    def graphique_repartition_montants(self, gestionnaire: GestionnaireAO, 
                                       sauvegarder: bool = True):
        """Graphique camembert de répartition des montants par AO"""
        if not MATPLOTLIB_DISPONIBLE:
            print("❌ matplotlib non disponible")
            return None
            
        df = gestionnaire.generer_tableau_synthese()
        if df.empty:
            print("❌ Aucun AO à afficher")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        montants = df['Montant estimé (€)'].values
        labels = df['Référence'].values
        
        colors = plt.cm.Set3(np.linspace(0, 1, len(montants)))
        
        wedges, texts, autotexts = ax.pie(
            montants, 
            labels=labels, 
            autopct='%1.1f%%',
            colors=colors,
            startangle=90,
            explode=[0.02] * len(montants)
        )
        
        ax.set_title('Répartition des montants estimés par AO', 
                     fontsize=14, fontweight='bold')
        
        if sauvegarder:
            chemin = self.dossier_sortie / 'repartition_montants.png'
            plt.savefig(chemin, dpi=150, bbox_inches='tight')
            print(f"✅ Graphique sauvegardé: {chemin}")
        
        plt.show()
        return fig
    
    def graphique_timeline_ao(self, gestionnaire: GestionnaireAO,
                              sauvegarder: bool = True):
        """Graphique timeline des AO et leurs dates limites"""
        if not MATPLOTLIB_DISPONIBLE:
            print("❌ matplotlib non disponible")
            return None
            
        aos = list(gestionnaire.appels_offres.values())
        aos_avec_date = [ao for ao in aos if ao.date_limite is not None]
        
        if not aos_avec_date:
            print("❌ Aucun AO avec date limite définie")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        references = [ao.reference for ao in aos_avec_date]
        dates = [ao.date_limite for ao in aos_avec_date]
        jours_restants = [ao.jours_restants() for ao in aos_avec_date]
        
        # Couleurs selon urgence
        colors = ['red' if j < 7 else 'orange' if j < 14 else 'green' for j in jours_restants]
        
        y_pos = range(len(references))
        ax.barh(y_pos, jours_restants, color=colors, alpha=0.8)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(references)
        ax.set_xlabel('Jours restants')
        ax.set_title('Délais restants par Appel d\'Offres', fontsize=14, fontweight='bold')
        
        # Ligne verticale pour aujourd'hui + 7 jours (seuil d'urgence)
        ax.axvline(x=7, color='red', linestyle='--', label='Seuil urgence (7j)')
        ax.legend()
        
        if sauvegarder:
            chemin = self.dossier_sortie / 'timeline_ao.png'
            plt.savefig(chemin, dpi=150, bbox_inches='tight')
            print(f"✅ Graphique sauvegardé: {chemin}")
        
        plt.show()
        return fig
    
    def graphique_matrice_risques(self, ao: AppelOffre, sauvegarder: bool = True):
        """Matrice des risques pour un AO"""
        if not MATPLOTLIB_DISPONIBLE:
            print("❌ matplotlib non disponible")
            return None
            
        if not ao.risques:
            print("❌ Aucun risque défini pour cet AO")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Créer la grille
        for i in range(4):
            ax.axhline(y=i, color='gray', linestyle='-', alpha=0.3)
            ax.axvline(x=i, color='gray', linestyle='-', alpha=0.3)
        
        # Zones de couleur
        # Zone verte (faible risque)
        ax.fill_between([0, 1], [0, 0], [1, 1], color='green', alpha=0.2)
        ax.fill_between([0, 1], [1, 1], [2, 2], color='green', alpha=0.2)
        ax.fill_between([1, 2], [0, 0], [1, 1], color='green', alpha=0.2)
        
        # Zone orange (risque modéré)
        ax.fill_between([0, 1], [2, 2], [3, 3], color='orange', alpha=0.2)
        ax.fill_between([1, 2], [1, 1], [2, 2], color='orange', alpha=0.2)
        ax.fill_between([2, 3], [0, 0], [1, 1], color='orange', alpha=0.2)
        ax.fill_between([1, 2], [2, 2], [3, 3], color='orange', alpha=0.2)
        ax.fill_between([2, 3], [1, 1], [2, 2], color='orange', alpha=0.2)
        
        # Zone rouge (risque élevé)
        ax.fill_between([2, 3], [2, 2], [3, 3], color='red', alpha=0.2)
        
        # Placer les risques
        proba_map = {"Faible": 0.5, "Moyen": 1.5, "Élevé": 2.5}
        impact_map = {"Faible": 0.5, "Moyen": 1.5, "Élevé": 2.5}
        
        for i, risque in enumerate(ao.risques):
            x = proba_map.get(risque["probabilite"], 1.5)
            y = impact_map.get(risque["impact"], 1.5)
            ax.scatter(x, y, s=200, zorder=5, edgecolors='black', linewidths=2)
            ax.annotate(f"R{i+1}", (x, y), ha='center', va='center', fontsize=10, fontweight='bold')
        
        ax.set_xlim(0, 3)
        ax.set_ylim(0, 3)
        ax.set_xticks([0.5, 1.5, 2.5])
        ax.set_xticklabels(['Faible', 'Moyen', 'Élevé'])
        ax.set_yticks([0.5, 1.5, 2.5])
        ax.set_yticklabels(['Faible', 'Moyen', 'Élevé'])
        ax.set_xlabel('Probabilité', fontsize=12)
        ax.set_ylabel('Impact', fontsize=12)
        ax.set_title(f'Matrice des risques - {ao.reference}', fontsize=14, fontweight='bold')
        
        # Légende des risques
        legend_text = "\n".join([f"R{i+1}: {r['description'][:40]}..." if len(r['description']) > 40 
                                 else f"R{i+1}: {r['description']}" 
                                 for i, r in enumerate(ao.risques)])
        ax.text(3.1, 1.5, legend_text, fontsize=9, va='center', 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if sauvegarder:
            chemin = self.dossier_sortie / f'matrice_risques_{ao.reference}.png'
            plt.savefig(chemin, dpi=150, bbox_inches='tight')
            print(f"✅ Graphique sauvegardé: {chemin}")
        
        plt.show()
        return fig


# ==============================================================================
# 6. DÉMONSTRATION ET UTILISATION
# ==============================================================================

def demonstration():
    """
    Démonstration complète de l'outil.
    """
    print("="*80)
    print("       TABLEAU DE BORD AUTOMATISÉ - APPELS D'OFFRES")
    print("       Digitalisation de la phase d'appel d'offres")
    print("="*80)
    print()
    
    # Créer le gestionnaire
    gestionnaire = GestionnaireAO()
    
    # === Créer un premier AO ===
    ao1 = AppelOffre(
        reference="AO-2024-001",
        intitule="Construction d'un pont routier - Commune X",
        maitre_ouvrage="Direction des Travaux Publics"
    )
    ao1.date_limite = datetime.now() + timedelta(days=15)
    
    # Ajouter des lots
    ao1.ajouter_lot(1, "Terrassements généraux", 250000)
    ao1.ajouter_lot(2, "Ouvrages en béton armé", 450000)
    ao1.ajouter_lot(3, "Chaussée et revêtements", 180000)
    
    # Ajouter des postes de coûts
    ao1.ajouter_poste_cout("Béton B25", 500, 120, "m³")
    ao1.ajouter_poste_cout("Acier HA", 25000, 1.5, "kg")
    ao1.ajouter_poste_cout("Terrassements", 3000, 15, "m³")
    ao1.ajouter_poste_cout("Coffrages", 800, 45, "m²")
    ao1.ajouter_poste_cout("Enrobés", 2500, 85, "m²")
    
    # Ajouter des risques
    ao1.ajouter_risque(
        "Conditions géotechniques défavorables",
        "Moyen", "Élevé",
        "Prévoir études complémentaires"
    )
    ao1.ajouter_risque(
        "Délais de livraison matériaux",
        "Faible", "Moyen",
        "Anticiper les commandes"
    )
    ao1.ajouter_risque(
        "Intempéries période hivernale",
        "Élevé", "Moyen",
        "Adapter le planning"
    )
    
    gestionnaire.ajouter_ao(ao1)
    
    # === Créer un deuxième AO ===
    ao2 = AppelOffre(
        reference="AO-2024-002",
        intitule="Réhabilitation réseau d'assainissement",
        maitre_ouvrage="Ville Y"
    )
    ao2.date_limite = datetime.now() + timedelta(days=5)  # Urgent!
    
    ao2.ajouter_lot(1, "Canalisation DN400", 320000)
    ao2.ajouter_lot(2, "Regards et ouvrages annexes", 85000)
    
    ao2.ajouter_poste_cout("Tuyaux PVC DN400", 1200, 180, "ml")
    ao2.ajouter_poste_cout("Regards béton", 15, 2500, "U")
    ao2.ajouter_poste_cout("Terrassements en tranchée", 2400, 25, "m³")
    
    ao2.ajouter_risque(
        "Réseaux existants non répertoriés",
        "Élevé", "Élevé",
        "DICT obligatoire + détection"
    )
    
    gestionnaire.ajouter_ao(ao2)
    
    # === Créer un troisième AO ===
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
    
    # === Afficher les résultats ===
    print("\n" + "="*80)
    print("                    SYNTHÈSE DES APPELS D'OFFRES")
    print("="*80 + "\n")
    
    df_synthese = gestionnaire.generer_tableau_synthese()
    print(df_synthese.to_string(index=False))
    
    print("\n" + "-"*80)
    print("                    AO URGENTS (< 7 jours)")
    print("-"*80 + "\n")
    
    ao_urgents = gestionnaire.lister_ao_urgents()
    if ao_urgents:
        for ao in ao_urgents:
            print(f"  ⚠️  {ao.reference}: {ao.intitule} ({ao.jours_restants()} jours)")
    else:
        print("  ✅ Aucun AO urgent")
    
    print("\n" + "-"*80)
    print("                    STATISTIQUES GLOBALES")
    print("-"*80 + "\n")
    
    stats = gestionnaire.calculer_statistiques()
    for cle, valeur in stats.items():
        if isinstance(valeur, float):
            print(f"  • {cle}: {valeur:,.2f}")
        else:
            print(f"  • {cle}: {valeur}")
    
    # === Aide à la décision ===
    print("\n" + "="*80)
    print("                    AIDE À LA DÉCISION")
    print("="*80 + "\n")
    
    aide = AideDecision()
    
    # Évaluer le premier AO
    notes_ao1 = {
        "rentabilite": 7,
        "charge_travail": 8,
        "competence_tech": 9,
        "concurrence": 6,
        "risques": 5,
        "relation_client": 7
    }
    
    evaluation = aide.evaluer_ao(ao1, notes_ao1)
    print(f"AO: {evaluation['reference_ao']}")
    print(f"Score Global: {evaluation['score_global']}/10")
    print(f"Recommandation: {evaluation['recommandation']}")
    print("\nDétail de l'évaluation:")
    print(evaluation['details'].to_string(index=False))
    
    print("\n" + "-"*80)
    print(aide.matrice_decision(ao1))
    
    # === Exports ===
    print("\n" + "="*80)
    print("                    EXPORTS")
    print("="*80 + "\n")
    
    exporteur = ExporteurExcel("./exports_ao")
    exporteur.exporter_synthese_ao(gestionnaire)
    exporteur.exporter_detail_ao(ao1)
    
    # === Visualisations ===
    if MATPLOTLIB_DISPONIBLE:
        print("\n" + "="*80)
        print("                    VISUALISATIONS")
        print("="*80 + "\n")
        
        visualiseur = Visualiseur("./graphiques_ao")
        visualiseur.graphique_timeline_ao(gestionnaire)
        visualiseur.graphique_repartition_montants(gestionnaire)
        visualiseur.graphique_matrice_risques(ao1)
    
    print("\n" + "="*80)
    print("                    FIN DE LA DÉMONSTRATION")
    print("="*80)
    
    return gestionnaire, aide, exporteur


# ==============================================================================
# POINT D'ENTRÉE PRINCIPAL
# ==============================================================================

if __name__ == "__main__":
    # Lancer la démonstration
    gestionnaire, aide, exporteur = demonstration()
