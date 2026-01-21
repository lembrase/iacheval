# Outil CSV Hippique - OCR pour Courses Hippiques

Application web qui extrait automatiquement les données de tableaux hippiques à partir de captures d'écran et les convertit en format CSV structuré.

## 🚀 Fonctionnalités

- **OCR Intelligent**: Extraction automatique du texte des images via Tesseract OCR
- **Parsing Avancé**: Analyse automatique des données hippiques (numéros, noms, coefficients)
- **Multi-fichiers**: Traitement simultané de plusieurs captures d'écran
- **Prétraitement**: Filtres adaptatifs pour améliorer la qualité de l'OCR
- **Export CSV**: Génération de fichiers CSV compatibles avec Excel, Google Sheets, etc.
- **Interface Web**: Application Streamlit simple et intuitive

## 📋 Colonnes Extrautes

L'application extrait les colonnes suivantes :

| Colonne | Description | Exemple |
|---------|-------------|---------|
| **Num** | Numéro du cheval | `1`, `2`, `3`... |
| **Cheval** | Nom du cheval | `Heraldiq ue`, `Golden Visais`... |
| **Musique récente** | Performance récente | `(25)2a 6a 2a 7a Da` |
| **SA** | Sexe et âge | `M9`, `H10`, `F9`... |
| **Driver** | Driver/Jockey | `Le Moel Pl.`, `Feron Ch.`... |
| **Entr.** | Entraîneur | `Grift H.`, `Cincier D.`... |
| **Coeff forme Chv-Jck-Ent** | Coefficients de forme | `3.1-6.0-8.0` |
| **Coeff réussite Chv-Jck-Ent** | Coefficients de réussite | `0.0-10-4.5` |
| **Appétence C-S-D** | Appétence (Corde-Solo-Direct) | `4.3-0.0-5.2` |

## 🛠️ Installation

### Prérequis

1. **Python 3.8+**
2. **Tesseract OCR** (installation système requise)

### Installation de Tesseract OCR

#### Windows
```bash
# Télécharger et installer depuis:
# https://github.com/UB-Mannheim/tesseract/wiki

# Ajouter au PATH (exemple):
# C:\Program Files\Tesseract-OCR\
```

#### macOS
```bash
brew install tesseract
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-fra
```

### Installation des dépendances Python

```bash
pip install streamlit pytesseract pandas pillow opencv-python
```

## 🎯 Utilisation

### Lancer l'application

```bash
streamlit run app_csv_hippique.py
```

L'application s'ouvre automatiquement dans votre navigateur à l'adresse : `http://localhost:8501`

### Étapes d'utilisation

1. **Ouvrez l'application** dans votre navigateur
2. **Configurez les paramètres OCR** dans la barre latérale :
   - **Langue**: Sélectionnez `eng` pour les sites français (meilleure reconnaissance des chiffres)
   - **Seuil de confiance**: Ajustez selon la qualité de vos images
   - **Seuil adaptatif**: Activez pour les images avec variations d'éclairage
   - **Réduction du bruit**: Pour les images de mauvaise qualité

3. **Téléversez vos images** :
   - Cliquez sur la zone de téléversement
   - Sélectionnez une ou plusieurs captures d'écran (PNG, JPG, JPEG)
   - Les images s'affichent automatiquement

4. **Vérifiez l'extraction** :
   - L'application affiche le texte brut extrait
   - Les données sont automatiquement parsées et structurées
   - Un aperçu du tableau est montré

5. **Téléchargez le CSV** :
   - Cliquez sur le bouton "Télécharger le CSV"
   - Le fichier est généré avec toutes les données extraites

## 📸 Captures d'écran compatibles

L'application est optimisée pour les captures d'écran de :

- **letrot.com** ✓
- **pmu.fr** ✓
- **Autres sites hippiques** ✓

### Conseils pour de meilleurs résultats

✅ **Faire** :
- Utiliser des captures en haute résolution (1920x1080 ou plus)
- S'assurer d'un bon contraste texte/arrière-plan
- Capturer l'intégralité du tableau
- Utiliser le format PNG pour une meilleure qualité

❌ **Éviter** :
- Les images floues ou floues de mouvement
- Les ombres ou reflets sur l'écran
- Les images trop compressées (JPEG de mauvaise qualité)
- Les captures partielles du tableau

## 🔧 Configuration recommandée

### Pour letrot.com / pmu.fr

```
Langue OCR: eng
Seuil de confiance: 30
Seuil adaptatif: ✓ Activé
Réduction du bruit: ✗ Désactivé (sauf si image de mauvaise qualité)
```

### Pour images de mauvaise qualité

```
Langue OCR: eng
Seuil de confiance: 20
Seuil adaptatif: ✓ Activé
Réduction du bruit: ✓ Activé
```

## 🐛 Dépannage

### L'application ne démarre pas

```bash
# Vérifier que Tesseract est installé
tesseract --version

# Vérifier le chemin Tesseract
which tesseract

# Sur Linux, vérifier les langues disponibles
tesseract --list-langs
```

### L'OCR ne reconnaît pas le texte

1. **Vérifiez la qualité de l'image** :
   - L'image est-elle nette ?
   - Le texte est-il bien lisible ?
   - Y a-t-il des ombres ou reflets ?

2. **Ajustez les paramètres** :
   - Activez le "Seuil adaptatif"
   - Activez la "Réduction du bruit"
   - Baissez le "Seuil de confiance"

3. **Testez avec une image de meilleure qualité**

### Les données ne sont pas correctement extraites

1. **Vérifiez le format** : L'application attend un tableau avec des numéros en première colonne
2. **Vérifiez les coefficients** : Ils doivent être au format `X.Y-Z.A-W.B`
3. **Consultez le texte brut** : Dans l'application, cliquez sur "Voir le texte brut extrait"

### Erreurs de parsing

Si certaines lignes ne sont pas extraites :
- Vérifiez que chaque ligne commence bien par un numéro
- Assurez-vous que les coefficients sont bien formatés
- Le nom du cheval ne doit pas contenir de chiffres au début

## 📊 Exemple de sortie CSV

```csv
Num,Cheval,Musique récente,SA,Driver,Entr.,Coeff forme Chv-Jck-Ent,Coeff réussite Chv-Jck-Ent,Appétence C-S-D
1,Heraldiq ue,(25)2a 6a 2a 7a Da,M9,Le Moel Pl. Grift,H.,3.1-6.0-8.0,0.0-10-4.5,4.3-0.0-5.2
2,Golden Visais,(25)0a 6m 5a 1a 5a,H10,Feron Ch. Cincier,D.,8.1-5.4-2.2,7.5-1.8-5.0,4.7-1.7-8.5
3,Gregor 7a,(25)2m Da 1m 2a,H10,Brouwer D. Brouwer,D.,7.2-6.2-10,4.5-2.9-10,2.7-6.7-4.1
```

## 🔄 Intégration avec d'autres outils

Le fichier CSV généré peut être utilisé avec :
- **Microsoft Excel** : Ouvrir directement
- **Google Sheets** : Importer le fichier
- **Python/pandas** : `pd.read_csv('donnees_hippiques.csv')`
- **R** : `read.csv('donnees_hippiques.csv')`
- **Tableau** : Connexion au fichier CSV

## 📦 Fichiers inclus

- `app_csv_hippique.py` : Application Streamlit principale
- `test_hippique_v2.png` : Exemple d'image de test
- `test_realiste.png` : Exemple d'image plus réaliste
- `README.md` : Ce fichier de documentation

## 🤝 Contribution

Pour améliorer l'application :

1. **Ajout de nouveaux formats** : Modifiez la fonction `parse_hippique_line()`
2. **Amélioration OCR** : Ajoutez de nouvelles méthodes de prétraitement
3. **Nouvelles fonctionnalités** : Export vers d'autres formats (Excel, JSON)

## 📄 Licence

Cette application est fournie "en l'état" pour un usage personnel.

## 🆘 Support

En cas de problème :
1. Consultez la section "Dépannage" ci-dessus
2. Vérifiez que Tesseract est correctement installé
3. Testez avec l'image d'exemple fournie
4. Ajustez les paramètres OCR selon vos besoins

---

**Bonne chance dans vos courses hippiques ! 🏇**