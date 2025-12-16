import pandas as pd
from openai import OpenAI
import os 

API_KEY ="OPENAI_API_KEY"

def proceseaza_datele(nume_fisier):
    print(f'Incarc datele din {nume_fisier}')
    
    # 1. Deschide Excel-ul (CSV-ul)
    df=pd.read_csv(nume_fisier)
    
    # 2. Umple găurile
    df['Cantitate'] = df['Cantitate'].fillna(0)

    # 3. Filtrare
    df_valid=df[df['Status'] != 'Anulat'].copy() 
    
    # 4. Calculeaza banii
    df_valid['Cost_Total'] = df_valid['Cantitate'] * df_valid['Pret_Unitar']
    
    return df_valid


def genereaza_statistici(df):
    
    # 1. Calculeaza cati bani s-au cheltuit in total
    total_cheltuieli = df['Cost_Total'].sum()
    
    # 2. Grupeaza materialele 
    materiale_top = df.groupby('Material')['Cantitate'].sum().to_dict()

    # 3. Pregateste textul pentru AI
    rezumat = f'''
    Total Cheltuieli: {total_cheltuieli} RON
    Materiale folosite: {materiale_top}
    Numar tranzactii procesate: {len(df)}
    '''
    return rezumat


def scrie_raport (date_rezumate):
    print(f'AI-ul genereaza raportul...')
    client = OpenAI(api_key=API_KEY)
    
    # 1. Instrucțiunile (Prompt Engineering)
    prompt = f'''
    Esti un asistent de santier. 
    Pe baza datelor de mai jos, scrie un email scurt si formal catre Seful de Santier.
    Raporteaza cheltuielile si materialele. Daca sunt cheltuieli mari, mentioneaza asta.
    
    DATE:
    {date_rezumate}
    '''
    # 2. Apelul (Trimitem scrisoarea)
    raspuns = client.chat.completions.create (
        model = 'gpt-3.5-turbo',
        messages = [{'role':'user','content':prompt}]
    )
    
    # 3. Citirea raspunsului
    return raspuns.choices[0].message.content


def main():
    try:
        # 1. Cheamă curățătorul
        df_curat = proceseaza_datele('santier.csv')
        
        # 2. Cheamă contabilul
        stats = genereaza_statistici(df_curat)
        print(stats)
        
        # 3. Cheamă scriitorul (AI)
        email_final = scrie_raport(stats)
        
        # 4. Salvează rezultatul pe hard-disk
        with open('raport_zilnic.txt','w') as f:
            f.write(email_final)
            
        print('GATA!')
        
    except Exception as e:
        # Daca ceva crapa oriunde, prinde eroarea aici si nu inchide programul urat
        print(f"❌ Eroare: {e}")

if __name__ == "__main__":
    main()