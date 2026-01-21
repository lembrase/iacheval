import streamlit as st
import pandas as pd
from PIL import Image
import pytesseract
import cv2
import numpy as np
import io
import re
import os

# Configuration Tesseract
os.environ['TESSDATA_PREFIX'] = '/usr/share/tesseract-ocr/5/tessdata/'
pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'

st.set_page_config(
    page_title="Outil CSV Hippique",
    page_icon="📈",
    layout="wide"
)

st.title("🏇 Outil CSV Hippique - Upload Screenshots → CSV")
st.markdown("Téléversez vos captures d'écran de tableaux hippiques (ex. letrot.com) et obtenez un fichier CSV structuré.")

# Barre latérale de configuration
st.sidebar.title("⚙️ Configuration OCR")
ocr_lang = st.sidebar.selectbox("Langue OCR", ["eng", "fra", "fra+eng"], index=0, 
                               help="Sélectionnez la langue du texte dans vos images")
confidence_threshold = st.sidebar.slider("Seuil de confiance OCR", 0, 100, 30,
                                        help="Plus bas = plus permissif, plus haut = plus strict")

# Améliorations de prétraitement
st.sidebar.subheader("🔧 Prétraitement")
use_adaptive_thresh = st.sidebar.checkbox("Seuil adaptatif", value=True, 
                                         help="Améliore la binarisation pour des images avec variations d'éclairage")
use_denoising = st.sidebar.checkbox("Réduction du bruit", value=False,
                                   help="Applique un filtre de débruitage (plus lent mais peut améliorer la qualité)")

# Upload d'images
uploaded_files = st.file_uploader(
    "Téléversez vos captures d'écran", 
    type=["png", "jpg", "jpeg"], 
    accept_multiple_files=True,
    help="Sélectionnez une ou plusieurs images de tableaux hippiques"
)

def preprocess_image(image, use_adaptive=True, use_denoise=False):
    """Prétraite l'image pour améliorer l'OCR"""
    # Conversion en niveaux de gris
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Réduction du bruit optionnelle
    if use_denoise:
        gray = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    
    # Binarisation
    if use_adaptive:
        # Seuil adaptatif pour gérer les variations d'éclairage
        processed = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                         cv2.THRESH_BINARY, 11, 2)
    else:
        # Seuil d'Otsu simple
        _, processed = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return processed

def extract_coefficients(text):
    """Extrait les coefficients au format X.Y-Z.A-W.B"""
    # Pattern pour les coefficients (nombres avec ou sans décimal, séparés par des tirets)
    pattern = r'(\d+(?:\.\d+)?[-]\d+(?:\.\d+)?[-]\d+(?:\.\d+)?)'
    coeffs = re.findall(pattern, text)
    return coeffs

def parse_hippique_line(line):
    """Parse une ligne de données hippiques"""
    line = line.strip()
    if not line:
        return None
    
    # Vérifier si la ligne commence par un nombre (numéro de cheval)
    if not re.match(r'^\d+', line):
        return None
    
    # Remplacer les espaces multiples par un seul espace
    line = re.sub(r'\s+', ' ', line)
    
    # Extraire les coefficients d'abord
    coeffs = extract_coefficients(line)
    
    # Diviser la ligne en parties
    parts = line.split()
    
    if len(parts) < 9:
        return None
    
    try:
        # Numéro
        num = parts[0]
        
        # Identifier les positions des coefficients
        coeff_positions = []
        for i, part in enumerate(parts):
            if re.match(r'\d+(?:\.\d+)?[-]\d+(?:\.\d+)?[-]\d+(?:\.\d+)?', part):
                coeff_positions.append(i)
        
        # Si on a trouvé les coefficients, on peut parser le reste
        if len(coeff_positions) >= 3:
            # Le nom du cheval est entre le numéro et le premier coefficient
            cheval_end = coeff_positions[0] - 4  # Avant musique, SA, driver, entr
            cheval = ' '.join(parts[1:max(1, cheval_end)])
            
            # Musique récente (pattern avec parenthèses et lettres)
            musique_idx = coeff_positions[0] - 3
            musique = parts[musique_idx] if musique_idx > 0 and musique_idx < len(parts) else ""
            
            # SA (format M9, H10, F9, etc.)
            sa_idx = coeff_positions[0] - 2
            sa = parts[sa_idx] if sa_idx > 0 and sa_idx < len(parts) else ""
            
            # Driver
            driver_idx = coeff_positions[0] - 1
            driver = parts[driver_idx] if driver_idx > 0 and driver_idx < len(parts) else ""
            
            # Entr.
            entr_idx = coeff_positions[0]
            entr = parts[entr_idx] if entr_idx > 0 and entr_idx < len(parts) else ""
            
            # Coefficients
            coeff_forme = coeffs[0] if len(coeffs) > 0 else ""
            coeff_reussite = coeffs[1] if len(coeffs) > 1 else ""
            coeff_appetence = coeffs[2] if len(coeffs) > 2 else ""
            
            return {
                "Num": num,
                "Cheval": cheval,
                "Musique récente": musique,
                "SA": sa,
                "Driver": driver,
                "Entr.": entr,
                "Coeff forme Chv-Jck-Ent": coeff_forme,
                "Coeff réussite Chv-Jck-Ent": coeff_reussite,
                "Appétence C-S-D": coeff_appetence
            }
        
        # Fallback: parsing simple basé sur les positions
        if len(parts) >= 16:
            return {
                "Num": parts[0],
                "Cheval": ' '.join(parts[1:3]),
                "Musique récente": parts[3],
                "SA": parts[4],
                "Driver": ' '.join(parts[5:7]),
                "Entr.": parts[7],
                "Coeff forme Chv-Jck-Ent": '-'.join(parts[8:11]),
                "Coeff réussite Chv-Jck-Ent": '-'.join(parts[11:14]),
                "Appétence C-S-D": '-'.join(parts[14:17])
            }
        
    except Exception as e:
        st.warning(f"Erreur lors du parsing: {str(e)}")
        return None
    
    return None

if uploaded_files:
    all_data = []
    
    for uploaded_file in uploaded_files:
        st.subheader(f"📁 Traitement de : {uploaded_file.name}")
        
        # Lire l'image
        image = Image.open(uploaded_file)
        st.image(image, caption=f"Image : {uploaded_file.name}", use_column_width=True)
        
        # Convertir pour OpenCV
        uploaded_file.seek(0)
        img_cv = cv2.imdecode(np.frombuffer(uploaded_file.read(), np.uint8), cv2.IMREAD_COLOR)
        
        # Prétraitement
        with st.spinner("Prétraitement de l'image..."):
            processed = preprocess_image(img_cv, use_adaptive_thresh, use_denoising)
        
        # OCR
        with st.spinner("Extraction du texte (OCR)..."):
            custom_config = f'--psm 6 -l {ocr_lang}'
            text = pytesseract.image_to_string(processed, config=custom_config)
        
        # Afficher le texte brut (optionnel)
        with st.expander("📋 Voir le texte brut extrait"):
            st.text_area("Texte brut:", text, height=200)
        
        # Parser les données
        lines = text.split('\n')
        file_data = []
        
        with st.spinner("Analyse des données..."):
            for line in lines:
                parsed = parse_hippique_line(line)
                if parsed:
                    file_data.append(parsed)
        
        if file_data:
            df_file = pd.DataFrame(file_data)
            st.success(f"✅ {len(file_data)} chevaux extraits de {uploaded_file.name}")
            st.dataframe(df_file, use_container_width=True)
            all_data.extend(file_data)
        else:
            st.warning(f"⚠️ Aucune donnée valide extraite de {uploaded_file.name}")
        
        st.markdown("---")
    
    # Fusion finale
    if all_data:
        df_final = pd.DataFrame(all_data)
        
        # Nettoyer les données
        df_final = df_final.replace('', np.nan)
        
        st.subheader("📊 Données finales fusionnées:")
        st.dataframe(df_final, use_container_width=True)
        
        # Préparation du CSV avec formatage approprié
        csv_buffer = io.StringIO()
        df_final.to_csv(csv_buffer, index=False, sep=",", quoting=1)  # quoting=1 pour guillemets autour des textes
        
        # Bouton de téléchargement
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            st.download_button(
                label="📥 Télécharger le CSV",
                data=csv_buffer.getvalue(),
                file_name="donnees_hippiques.csv",
                mime="text/csv",
                help="Télécharge le fichier CSV avec toutes les données extraites",
                use_container_width=True
            )
        
        # Aperçu du format CSV
        with st.expander("📝 Aperçu du format CSV"):
            st.code(df_final.head(5).to_csv(index=False, sep=","), language="csv")
        
        # Statistiques
        st.subheader("📈 Statistiques:")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Nombre de chevaux", len(df_final))
        with col2:
            st.metric("Fichiers traités", len(uploaded_files))
        with col3:
            st.metric("Colonnes", len(df_final.columns))
        with col4:
            missing_data = df_final.isnull().sum().sum()
            st.metric("Valeurs manquantes", missing_data)
        
        # Conseils pour l'utilisation
        st.info("💡 **Conseils**: Pour de meilleurs résultats, utilisez des captures d'écran nettes avec un bon contraste. Si l'OCR ne fonctionne pas bien, essayez d'activer/désactiver le seuil adaptatif ou la réduction du bruit.")
        
    else:
        st.error("🚨 Aucune donnée n'a pu être extraite de vos images.")
        
        with st.expander("📸 Conseils pour améliorer la reconnaissance"):
            st.markdown("""
            ### 📸 Qualité d'image
            - Utilisez des captures d'écran en haute résolution (1920x1080 ou plus)
            - Assurez-vous que le texte est bien contrasté avec l'arrière-plan
            - Évitez les ombres, reflets ou distorsions
            
            ### 🔧 Paramètres OCR
            - **Langue**: Sélectionnez 'eng' pour les sites français (meilleure reconnaissance des chiffres)
            - **Seuil adaptatif**: Activez pour les images avec variations d'éclairage
            - **Réduction du bruit**: Peut aider pour les images de mauvaise qualité
            
            ### 📈 Format attendu
            L'application recherche des lignes commençant par un numéro, suivies de:
            - Nom du cheval
            - Musique récente (ex: (25)2a 6a 2a...)
            - SA (ex: M9, H10, F9...)
            - Driver et Entraîneur
            - Coefficients au format X.Y-Z.A-W.B
            """)

else:
    # Page d'accueil
    st.info("📤 Téléversez vos captures d'écran de tableaux hippiques pour commencer l'extraction")
    
    with st.expander("ℹ️ Comment ça marche ?"):
        st.markdown("""
        ### 📋 Étapes:
        1. **Upload**: Téléversez vos screenshots (PNG/JPG)
        2. **OCR**: L'application extrait automatiquement le texte de l'image
        3. **Parsing**: Les données sont analysées et structurées en colonnes
        4. **CSV**: Téléchargez le fichier CSV formaté
        
        ### 📝 Colonnes extraites:
        - **Num**: Numéro du cheval
        - **Cheval**: Nom du cheval
        - **Musique récente**: Performance récente
        - **SA**: Sexe et âge
        - **Driver**: Driver/Jockey
        - **Entr.**: Entraîneur
        - **Coeff forme Chv-Jck-Ent**: Coefficients de forme
        - **Coeff réussite Chv-Jck-Ent**: Coefficients de réussite
        - **Appétence C-S-D**: Appétence (Corde-Solo-Direct)
        
        ### 🎯 Compatible avec:
        - letrot.com
        - pmu.fr
        - Autres sites de courses hippiques
        """)
    
    # Afficher l'image d'exemple
    st.subheader("📸 Exemple d'image attendue:")
    st.image("/mnt/okcomputer/output/test_hippique_v2.png", use_column_width=True)