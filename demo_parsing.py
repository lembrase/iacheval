#!/usr/bin/env python3
"""
Démonstration du parsing de données hippiques
Ce script montre comment l'application parse le texte OCR extrait d'une image
"""

import re
import pandas as pd

def parse_hippique_line(line):
    """Parse une ligne de données hippiques"""
    line = line.strip()
    if not line:
        return None
    
    # Vérifier si la ligne commence par un nombre
    if not re.match(r'^\d+', line):
        return None
    
    # Remplacer les espaces multiples
    line = re.sub(r'\s+', ' ', line)
    
    # Extraire les coefficients (format: X.Y-Z.A-W.B)
    coeff_pattern = r'(\d+(?:\.\d+)?[-]\d+(?:\.\d+)?[-]\d+(?:\.\d+)?)'
    coeffs = re.findall(coeff_pattern, line)
    
    if len(coeffs) < 3:
        return None
    
    parts = line.split()
    
    try:
        num = parts[0]
        
        # Identifier les positions des coefficients
        coeff_indices = []
        for i, part in enumerate(parts):
            if re.match(r'\d+(?:\.\d+)?[-]\d+(?:\.\d+)?[-]\d+(?:\.\d+)?', part):
                coeff_indices.append(i)
        
        if len(coeff_indices) >= 3:
            # Le cheval est avant la musique (qui contient des parenthèses)
            cheval_parts = []
            i = 1
            while i < len(parts) and not re.search(r'\(\d+\)', parts[i]):
                cheval_parts.append(parts[i])
                i += 1
            
            cheval = ' '.join(cheval_parts)
            
            # Musique: tout ce qui contient des parenthèses et des lettres
            musique_parts = []
            while i < len(parts) and not re.match(r'^[MHF]\d+$', parts[i]):
                musique_parts.append(parts[i])
                i += 1
            musique = ' '.join(musique_parts)
            
            # SA (format M9, H10, F9, etc.)
            sa = parts[i] if i < len(parts) else ""
            i += 1
            
            # Driver (jusqu'au nom d'entraîneur qui a un point)
            driver_parts = []
            while i < len(parts) and i < coeff_indices[0] - 1:
                driver_parts.append(parts[i])
                i += 1
            driver = ' '.join(driver_parts)
            
            # Entr. (juste avant le premier coefficient)
            entr = parts[coeff_indices[0] - 1] if coeff_indices[0] - 1 > 0 else ""
            
            return {
                "Num": num,
                "Cheval": cheval,
                "Musique récente": musique,
                "SA": sa,
                "Driver": driver,
                "Entr.": entr,
                "Coeff forme Chv-Jck-Ent": coeffs[0],
                "Coeff réussite Chv-Jck-Ent": coeffs[1],
                "Appétence C-S-D": coeffs[2]
            }
        
    except Exception as e:
        print(f"Erreur lors du parsing: {e}")
        return None
    
    return None

def main():
    print("=" * 80)
    print("DÉMONSTRATION DU PARSING DE DONNÉES HIPPiques")
    print("=" * 80)
    
    # Exemple de texte brut (simulant la sortie OCR)
    sample_text = """1 Heraldiq ue (25)2a 6a 2a 7a Da M9 Le Moel Pl. Grift H. 3.1-6.0-8.0 0.0-10-4.5 4.3-0.0-5.2
2 Golden Visais (25)0a 6m 5a 1a 5a H10 Feron Ch. Cincier D. 8.1-5.4-2.2 7.5-1.8-5.0 4.7-1.7-8.5
3 Gregor 7a (25)2m Da 1m 2a H10 Brouwer D. Brouwer D. 7.2-6.2-10 4.5-2.9-10 2.7-6.7-4.1
4 Great Of Madrik (25)5a 7a 5a 9a 4a M10 Gelor mini G. Grift H. 6.6-6.3-8.0 6.4-1.6-4.5 6.6-6.7-8.1
5 Heros Des Mottes 9a (25)Dm 8a 8a 0a H9 Pacha N. Pacha N. 1.3-4.1-0.0 4.5-1.9-2.3 0.7-5.0-7.5"""
    
    print("\n📋 TEXTE BRUT (simulant la sortie OCR):")
    print("-" * 80)
    print(sample_text)
    
    print("\n🔍 ANALYSE ET PARSING:")
    print("-" * 80)
    
    lines = sample_text.strip().split('\n')
    data = []
    
    for i, line in enumerate(lines, 1):
        print(f"\nLigne {i}: {line[:60]}...")
        
        parsed = parse_hippique_line(line)
        if parsed:
            print(f"  ✅ EXTRACTION RÉUSSIE")
            print(f"     Num: {parsed['Num']}")
            print(f"     Cheval: {parsed['Cheval']}")
            print(f"     Musique: {parsed['Musique récente']}")
            print(f"     SA: {parsed['SA']}")
            print(f"     Driver: {parsed['Driver']}")
            print(f"     Entr.: {parsed['Entr.']}")
            print(f"     Coeff forme: {parsed['Coeff forme Chv-Jck-Ent']}")
            print(f"     Coeff réussite: {parsed['Coeff réussite Chv-Jck-Ent']}")
            print(f"     Appétence: {parsed['Appétence C-S-D']}")
            data.append(parsed)
        else:
            print(f"  ❌ ÉCHEC - Ligne non conforme au format attendu")
    
    if data:
        print("\n" + "=" * 80)
        print("📊 DONNÉES FINALES:")
        print("=" * 80)
        
        df = pd.DataFrame(data)
        print(df.to_string(index=False))
        
        print("\n" + "=" * 80)
        print("📋 FORMAT CSV:")
        print("=" * 80)
        print(df.to_csv(index=False))
        
        print("\n" + "=" * 80)
        print("📈 STATISTIQUES:")
        print("=" * 80)
        print(f"Nombre de chevaux extraits: {len(df)}")
        print(f"Nombre de colonnes: {len(df.columns)}")
        print(f"Colonnes: {', '.join(df.columns)}")
        
        # Sauvegarder en CSV
        df.to_csv('demo_output.csv', index=False)
        print(f"\n✅ Fichier demo_output.csv généré avec succès!")
    
    else:
        print("\n❌ Aucune donnée n'a pu être extraite.")
    
    print("\n" + "=" * 80)
    print("FIN DE LA DÉMONSTRATION")
    print("=" * 80)

if __name__ == "__main__":
    main()