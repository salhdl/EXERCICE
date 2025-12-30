import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION STREAMLIT
# ============================================================================
st.set_page_config(
    page_title="Outil de Priorisation - Élèves à Aider",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .priority-1 { border-left-color: #d62728; }
    .priority-2 { border-left-color: #ff7f0e; }
    .priority-3 { border-left-color: #2ca02c; }
    h1 { color: #1f77b4; font-weight: bold; }
    h2 { color: #333; margin-top: 30px; }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# CHARGER LES DONNÉES
# ============================================================================
@st.cache_data
def load_data(uploaded_file=None):
    """Charger les données depuis un fichier ou générer un dataset de démo"""
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(uploaded_file, encoding='latin-1')
    else:
        # Générer un dataset de démo
        np.random.seed(42)
        n_students = 200
        
        df = pd.DataFrame({
            'StudentID': range(1, n_students + 1),
            'sex': np.random.choice(['M', 'F'], n_students),
            'age': np.random.randint(15, 23, n_students),
            'absences': np.random.randint(0, 90, n_students),
            'studytime': np.random.choice([1, 2, 3, 4], n_students, p=[0.3, 0.3, 0.2, 0.2]),
            'Walc': np.random.choice([1, 2, 3, 4, 5], n_students, p=[0.4, 0.25, 0.2, 0.1, 0.05]),
            'Dalc': np.random.choice([1, 2, 3, 4, 5], n_students, p=[0.5, 0.25, 0.15, 0.07, 0.03]),
            'failures': np.random.choice([0, 1, 2, 3], n_students, p=[0.6, 0.2, 0.1, 0.1]),
            'health': np.random.choice([1, 2, 3, 4, 5], n_students, p=[0.05, 0.1, 0.25, 0.4, 0.2]),
            'schoolsup': np.random.choice(['yes', 'no'], n_students, p=[0.3, 0.7]),
            'famsup': np.random.choice(['yes', 'no'], n_students, p=[0.3, 0.7]),
            'paid': np.random.choice(['yes', 'no'], n_students, p=[0.25, 0.75]),
            'activities': np.random.choice(['yes', 'no'], n_students, p=[0.5, 0.5]),
            'famrel': np.random.choice([1, 2, 3, 4, 5], n_students, p=[0.05, 0.1, 0.2, 0.4, 0.25]),
            'Medu': np.random.choice([0, 1, 2, 3, 4], n_students, p=[0.05, 0.15, 0.25, 0.35, 0.2]),
            'romantic': np.random.choice(['yes', 'no'], n_students, p=[0.25, 0.75]),
        })
        
        # Générer les notes en fonction des facteurs
        base_grade = 15
        df['FinalGrade'] = (
            base_grade 
            - (df['absences'] / 10) * 0.5
            - (5 - df['studytime']) * 0.8
            - (df['Walc'] - 1) * 0.4
            - (df['Dalc'] - 1) * 0.3
            - (df['failures']) * 1.5
            + (df['health'] - 3) * 0.5
            + (df['famrel'] - 3) * 0.3
            + (df['Medu'] - 2) * 0.2
            + np.random.normal(0, 1.5, n_students)
        )
        df['FinalGrade'] = df['FinalGrade'].clip(0, 20).round(1)
    
    return df

# ============================================================================
# CALCULER LES MÉTRIQUES
# ============================================================================
def calculate_risk_score(df):
    """Calculer le score de risque pour chaque élève"""
    df = df.copy()
    
    df['risk_score'] = 0
    df['risk_details'] = ""
    
    # Facteur 1: Absences
    absence_threshold = df['absences'].quantile(0.75)
    df.loc[df['absences'] > absence_threshold, 'risk_score'] += 1
    df.loc[df['absences'] > absence_threshold, 'risk_details'] += "Absences élevées | "
    
    # Facteur 2: Temps d'étude
    df.loc[df['studytime'] <= 1, 'risk_score'] += 1
    df.loc[df['studytime'] <= 1, 'risk_details'] += "Étude insuffisante | "
    
    # Facteur 3: Alcool
    df.loc[(df['Walc'] >= 4) | (df['Dalc'] >= 4), 'risk_score'] += 1
    df.loc[(df['Walc'] >= 4) | (df['Dalc'] >= 4), 'risk_details'] += "Alcool élevé | "
    
    # Facteur 4: Échecs antérieurs
    df.loc[df['failures'] > 0, 'risk_score'] += 1
    df.loc[df['failures'] > 0, 'risk_details'] += "Échecs antérieurs | "
    
    # Facteur 5: Santé
    df.loc[df['health'] <= 2, 'risk_score'] += 1
    df.loc[df['health'] <= 2, 'risk_details'] += "Santé faible | "
    
    # Nettoyer la colonne risk_details
    df['risk_details'] = df['risk_details'].str.rstrip('| ')
    
    return df

def categorize_priority(row):
    """Catégoriser la priorité d'intervention"""
    if row['FinalGrade'] < 10 and row['risk_score'] >= 3:
        return '🔴 CRITIQUE', 1
    elif row['FinalGrade'] < 12 and row['risk_score'] >= 2:
        return '🟠 HAUTE', 2
    elif row['FinalGrade'] < 14 or row['risk_score'] >= 4:
        return '🟡 MOYENNE', 3
    else:
        return '🟢 FAIBLE', 4

# ============================================================================
# INTERFACE PRINCIPALE
# ============================================================================
st.title("📊 Outil de Priorisation - Accompagnement des Élèves")
st.markdown("""
Cet outil aide les conseillers pédagogiques à **identifier et prioriser** les élèves 
qui ont besoin d'un accompagnement personnalisé basé sur données.
""")

# Sidebar: Upload de données
st.sidebar.header("⚙️ Configuration")
uploaded_file = st.sidebar.file_uploader("Charger un fichier CSV", type=['csv'])

# Charger les données
df = load_data(uploaded_file)
df = calculate_risk_score(df)
df['Priority'], df['Priority_Level'] = zip(*df.apply(categorize_priority, axis=1))

# Filtres
st.sidebar.header("🔍 Filtres")
col1, col2 = st.sidebar.columns(2)

with col1:
    min_grade = st.sidebar.slider("Note minimale", 0, 20, 0, key='min_grade')
    
with col2:
    max_grade = st.sidebar.slider("Note maximale", 0, 20, 20, key='max_grade')

min_risk = st.sidebar.slider("Score de risque minimum", 0, 5, 0)
priority_filter = st.sidebar.multiselect(
    "Niveaux de priorité",
    ['🔴 CRITIQUE', '🟠 HAUTE', '🟡 MOYENNE', '🟢 FAIBLE'],
    default=['🔴 CRITIQUE', '🟠 HAUTE', '🟡 MOYENNE', '🟢 FAIBLE']
)

# Appliquer les filtres
df_filtered = df[
    (df['FinalGrade'] >= min_grade) &
    (df['FinalGrade'] <= max_grade) &
    (df['risk_score'] >= min_risk) &
    (df['Priority'].isin(priority_filter))
]

# ============================================================================
# SECTION 1: MÉTRIQUES CLÉS
# ============================================================================
st.header("📈 Vue d'ensemble")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total élèves", len(df), f"Affichés: {len(df_filtered)}")

with col2:
    critical = len(df[df['Priority'] == '🔴 CRITIQUE'])
    st.metric("Cas critiques", critical, f"{critical/len(df)*100:.1f}%")

with col3:
    avg_grade = df['FinalGrade'].mean()
    st.metric("Note moyenne", f"{avg_grade:.1f}/20", None)

with col4:
    below_10 = len(df[df['FinalGrade'] < 10])
    st.metric("En difficulté (<10)", below_10, f"{below_10/len(df)*100:.1f}%")

with col5:
    with_support = len(df[df['schoolsup'] == 'yes'])
    st.metric("Avec soutien", with_support, f"{with_support/len(df)*100:.1f}%")

# ============================================================================
# SECTION 2: MATRICE DE PRIORISATION (GRAPHE PRINCIPAL)
# ============================================================================
st.header("🎯 Matrice de Priorisation - Où intervenir en priorité")

# Créer le graphe interactif
fig_matrix = go.Figure()

# Ajouter les élèves par catégorie de priorité
colors_map = {
    '🔴 CRITIQUE': '#d62728',
    '🟠 HAUTE': '#ff7f0e',
    '🟡 MOYENNE': '#f39c12',
    '🟢 FAIBLE': '#2ca02c'
}

for priority in ['🔴 CRITIQUE', '🟠 HAUTE', '🟡 MOYENNE', '🟢 FAIBLE']:
    df_priority = df[df['Priority'] == priority]
    
    fig_matrix.add_trace(go.Scatter(
        x=df_priority['risk_score'],
        y=df_priority['FinalGrade'],
        mode='markers',
        name=priority,
        marker=dict(
            size=10,
            color=colors_map[priority],
            opacity=0.7,
            line=dict(width=1, color='white')
        ),
        text=[f"<b>Élève {sid}</b><br>Note: {grade:.1f}/20<br>Score risque: {risk}<br>{details}" 
              for sid, grade, risk, details in zip(
                  df_priority['StudentID'],
                  df_priority['FinalGrade'],
                  df_priority['risk_score'],
                  df_priority['risk_details']
              )],
        hovertemplate='%{text}<extra></extra>'
    ))

# Ajouter les zones de priorité
fig_matrix.add_shape(
    type="rect",
    x0=3, y0=0, x1=5, y1=10,
    fillcolor="#d62728", opacity=0.1,
    line=dict(color="#d62728", width=2, dash="dash"),
    name="Priorité 1"
)

fig_matrix.add_annotation(
    x=4, y=1, text="<b>PRIORITÉ 1<br>(Critique)</b>", showarrow=False,
    font=dict(size=10, color="#d62728")
)

fig_matrix.update_layout(
    title="Matrice de Priorisation: Score de Risque vs Notes",
    xaxis_title="Score de Risque (0=aucun problème, 5=tous les problèmes)",
    yaxis_title="Note Finale en Mathématiques (/20)",
    hovermode='closest',
    width=1200,
    height=600,
    template='plotly_white',
    xaxis=dict(range=[0, 5], dtick=1),
    yaxis=dict(range=[0, 20]),
    showlegend=True
)

st.plotly_chart(fig_matrix, use_container_width=True)

st.info("""
📍 **Comment lire cette matrice:**
- **Haut-Gauche** = Mauvaises notes + peu de problèmes = Simple à aider
- **Haut-Droit** = Bonnes notes + plusieurs problèmes = Prévention nécessaire
- **Bas-Gauche** = Mauvaises notes + beaucoup de problèmes = Cas complexe et urgent ⚠️
- **Bas-Droit** = Bonnes notes + peu de problèmes = Élèves autonomes ✓
""")

# ============================================================================
# SECTION 3: LISTE DES ÉLÈVES À AIDER (TRIÉE PAR PRIORITÉ)
# ============================================================================
st.header("👥 Liste des élèves à accompagner")

# Trier par priorité et note
df_sorted = df_filtered.sort_values(['Priority_Level', 'FinalGrade'])

# Affichage avec colonnes clés
display_cols = ['StudentID', 'Priority', 'FinalGrade', 'risk_score', 'absences', 
                'studytime', 'Walc', 'failures', 'health', 'schoolsup', 'risk_details']
df_display = df_sorted[display_cols].copy()

# Renommer les colonnes pour lisibilité
df_display.columns = ['ID', 'Priorité', 'Note', 'Score Risque', 'Absences', 
                      'Étude (h/sem)', 'Alcool WE', 'Échecs', 'Santé', 'Soutien', 'Facteurs']

# Formater et afficher
st.dataframe(
    df_display,
    use_container_width=True,
    height=400,
    column_config={
        "Priorité": st.column_config.TextColumn(width="small"),
        "Note": st.column_config.NumberColumn(format="%.1f"),
        "Score Risque": st.column_config.NumberColumn(),
        "Absences": st.column_config.NumberColumn(),
        "Étude (h/sem)": st.column_config.NumberColumn(),
        "Soutien": st.column_config.TextColumn(),
    }
)

# ============================================================================
# SECTION 4: ANALYSES DÉTAILLÉES (TABS)
# ============================================================================
st.header("📊 Analyses détaillées")

tab1, tab2, tab3, tab4 = st.tabs([
    "Facteurs de risque",
    "Distribution des notes",
    "Effet du soutien",
    "Comportements & contexte"
])

# ============ TAB 1: FACTEURS DE RISQUE ============
with tab1:
    st.subheader("📌 Analyse des facteurs de risque")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Absences vs Notes
        fig_absences = px.scatter(
            df,
            x='absences',
            y='FinalGrade',
            trendline='ols',
            title='Absences vs Notes',
            labels={'absences': 'Nombre d\'absences', 'FinalGrade': 'Note (/20)'},
            color='risk_score',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig_absences, use_container_width=True)
    
    with col2:
        # Temps d'étude avec libellés explicites
        study_labels = {1: '<2h/sem', 2: '2-5h/sem', 3: '5-10h/sem', 4: '>10h/sem'}
        df_study = df.copy()
        df_study['studytime_label'] = df_study['studytime'].map(study_labels)
        df_study_grouped = df_study.groupby(['studytime', 'studytime_label'])['FinalGrade'].agg(['mean', 'std', 'count']).reset_index()
        
        fig_study = px.bar(
            df_study_grouped,
            x='studytime_label',
            y='mean',
            error_y='std',
            title='Temps d\'étude hebdomadaire vs Notes',
            labels={'studytime_label': 'Temps d\'étude hebdomadaire', 'mean': 'Note moyenne (/20)'},
            color_discrete_sequence=['#3498db'],
            hover_data={'count': True, 'mean': ':.2f', 'std': ':.2f'}
        )
        fig_study.update_xaxes(categoryorder='array', categoryarray=['<2h/sem', '2-5h/sem', '5-10h/sem', '>10h/sem'])
        fig_study.update_traces(hovertemplate='<b>%{x}</b><br>Note moyenne: %{y:.1f}/20<br>Écart-type: %{customdata[1]:.2f}<br>Nombre d\'élèves: %{customdata[0]}<extra></extra>')
        st.plotly_chart(fig_study, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        # Échecs antérieurs
        df_failures = df[df['failures'] <= 3].copy()
        fig_failures = px.bar(
            df_failures.groupby('failures')['FinalGrade'].mean().reset_index(),
            x='failures',
            y='FinalGrade',
            title='Échecs antérieurs vs Notes',
            labels={'failures': 'Nombre d\'échecs', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_sequence=['#e74c3c']
        )
        st.plotly_chart(fig_failures, use_container_width=True)
    
    with col4:
        # Alcool - EN LIGNE (données ordonnées 1->5)
        alcohol_labels = {1: 'Très faible', 2: 'Faible', 3: 'Moyen', 4: 'Élevé', 5: 'Très élevé'}
        df_alcohol = df.copy()
        df_alcohol['walc_label'] = df_alcohol['Walc'].map(alcohol_labels)
        df_alcohol_grouped = df_alcohol.groupby(['Walc', 'walc_label'])['FinalGrade'].agg(['mean', 'std', 'count']).reset_index()
        
        fig_alcohol = px.line(
            df_alcohol_grouped,
            x='Walc',
            y='mean',
            markers=True,
            title='Consommation d\'alcool (week-end) vs Notes',
            labels={'Walc': 'Niveau de consommation', 'mean': 'Note moyenne (/20)'},
            color_discrete_sequence=['#e74c3c']
        )
        fig_alcohol.update_xaxes(title='Niveau de consommation d\'alcool', tickvals=[1, 2, 3, 4, 5], ticktext=['Très faible', 'Faible', 'Moyen', 'Élevé', 'Très élevé'])
        st.plotly_chart(fig_alcohol, use_container_width=True)

# ============ TAB 2: DISTRIBUTION DES NOTES ============
with tab2:
    st.subheader("📊 Distribution des notes")
    
    fig_dist = px.histogram(
        df,
        x='FinalGrade',
        nbins=20,
        title='Distribution des notes en mathématiques',
        labels={'FinalGrade': 'Note (/20)', 'count': 'Nombre d\'élèves'},
        color_discrete_sequence=['#3498db']
    )
    
    fig_dist.add_vline(x=df['FinalGrade'].mean(), line_dash="dash", 
                       line_color="red", annotation_text=f"Moyenne: {df['FinalGrade'].mean():.1f}")
    
    st.plotly_chart(fig_dist, use_container_width=True)

# ============ TAB 3: EFFET DU SOUTIEN ============
with tab3:
    st.subheader("🎯 Impact du soutien scolaire et familial")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Soutien scolaire + familial
        fig_support = px.bar(
            df.groupby(['schoolsup', 'famsup'])['FinalGrade'].mean().reset_index(),
            x='schoolsup',
            y='FinalGrade',
            color='famsup',
            barmode='group',
            title='Soutien scolaire vs familial',
            labels={'schoolsup': 'Soutien scolaire', 'famsup': 'Soutien familial', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_map={'yes': '#27ae60', 'no': '#e74c3c'}
        )
        st.plotly_chart(fig_support, use_container_width=True)
    
    with col2:
        # Cours payants
        fig_paid = px.bar(
            df.groupby('paid')['FinalGrade'].mean().reset_index(),
            x='paid',
            y='FinalGrade',
            title='Cours payants supplémentaires',
            labels={'paid': 'Cours payants', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_sequence=['#e74c3c', '#27ae60']
        )
        st.plotly_chart(fig_paid, use_container_width=True)

# ============ TAB 4: COMPORTEMENTS & CONTEXTE ============
with tab4:
    st.subheader("🔍 Comportements et contexte familial")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Santé - EN LIGNE (données ordonnées 1->5)
        fig_health = px.line(
            df.groupby('health')['FinalGrade'].mean().reset_index(),
            x='health',
            y='FinalGrade',
            markers=True,
            title='État de santé vs Notes',
            labels={'health': 'État de santé', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_sequence=['#27ae60']
        )
        fig_health.update_xaxes(title='État de santé', tickvals=[1, 2, 3, 4, 5], ticktext=['Très mauvais', 'Mauvais', 'Moyen', 'Bon', 'Très bon'])
        st.plotly_chart(fig_health, use_container_width=True)
    
    with col2:
        # Activités extrascolaires
        fig_activities = px.bar(
            df.groupby('activities')['FinalGrade'].mean().reset_index(),
            x='activities',
            y='FinalGrade',
            title='Activités extrascolaires vs Notes',
            labels={'activities': 'Participe à des activités', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_sequence=['#f39c12', '#3498db']
        )
        st.plotly_chart(fig_activities, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        # Relations familiales - EN LIGNE (données ordonnées 1->5)
        fig_famrel = px.line(
            df.groupby('famrel')['FinalGrade'].mean().reset_index(),
            x='famrel',
            y='FinalGrade',
            markers=True,
            title='Qualité des relations familiales vs Notes',
            labels={'famrel': 'Relations familiales', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_sequence=['#3498db']
        )
        fig_famrel.update_xaxes(title='Relations familiales', tickvals=[1, 2, 3, 4, 5], ticktext=['Très mauvaises', 'Mauvaises', 'Moyennes', 'Bonnes', 'Excellentes'])
        st.plotly_chart(fig_famrel, use_container_width=True)
    
    with col4:
        # Éducation des parents - EN LIGNE (données ordonnées 0->4)
        fig_medu = px.line(
            df.groupby('Medu')['FinalGrade'].mean().reset_index(),
            x='Medu',
            y='FinalGrade',
            markers=True,
            title='Éducation de la mère vs Notes',
            labels={'Medu': 'Niveau éducation mère', 'FinalGrade': 'Note moyenne (/20)'},
            color_discrete_sequence=['#9467bd']
        )
        fig_medu.update_xaxes(title='Niveau éducation mère', tickvals=[0, 1, 2, 3, 4], ticktext=['Aucune', 'Primaire', '5-9ème', 'Secondaire', 'Supérieur'])
        st.plotly_chart(fig_medu, use_container_width=True)

# ============================================================================
# SECTION 5: EXPORT DES DONNÉES
# ============================================================================
st.header("💾 Export et actions")

col1, col2, col3 = st.columns(3)

with col1:
    csv = df_sorted.to_csv(index=False)
    st.download_button(
        label="📥 Télécharger liste complète (CSV)",
        data=csv,
        file_name=f"eleves_a_aider_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

with col2:
    # Rapport pour les cas critiques
    df_critical = df[df['Priority'] == '🔴 CRITIQUE'].sort_values('FinalGrade')
    report = f"""
RAPPORT: CAS CRITIQUES - {datetime.now().strftime('%d/%m/%Y')}
{'='*60}

Nombre de cas critiques: {len(df_critical)}

DÉTAILS:
{df_critical[['StudentID', 'FinalGrade', 'risk_score', 'risk_details']].to_string()}

RECOMMANDATIONS:
- Intervention immédiate pour ces élèves
- Contacter les familles
- Mettre en place un suivi structuré
- Envisager du tutorat/soutien personnalisé
    """
    st.download_button(
        label="📄 Rapport cas critiques",
        data=report,
        file_name=f"rapport_critique_{datetime.now().strftime('%Y%m%d')}.txt",
        mime="text/plain"
    )

with col3:
    st.info(f"""
    📊 **Statistiques du jour:**
    - Total élèves: {len(df)}
    - Cas critiques: {len(df[df['Priority'] == '🔴 CRITIQUE'])}
    - Cas hauts: {len(df[df['Priority'] == '🟠 HAUTE'])}
    - Cas moyens: {len(df[df['Priority'] == '🟡 MOYENNE'])}
    - Cas stables: {len(df[df['Priority'] == '🟢 FAIBLE'])}
    """)

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 12px;'>
    <p>Outil de priorisation développé pour le Ministério da Educação</p>
    <p>Basé sur l'analyse scientifique des données - Mise à jour: """ + datetime.now().strftime('%d/%m/%Y %H:%M') + """</p>
</div>
""", unsafe_allow_html=True)