import pandas as pd
import os
from datetime import datetime

def sayfa_bazli_isle(dosya_yolu, kayit_yolu, limit=500):
    """
    FATURA AŞIM sayfasından sadece GERÇEK AŞIMLARI (paket dışı) gösteren versiyon
    """
    print("="*60)
    print("📊 GSM AŞIM ANALİZİ BAŞLATILDI")
    print("="*60)
    
    try:
        # Excel'i oku
        xl = pd.ExcelFile(dosya_yolu)
        sayfalar = xl.sheet_names
        print(f"📑 Sayfalar: {sayfalar}")
        
        # FATURA AŞIM sayfasını bul
        fatura_asim = None
        for s in sayfalar:
            if "FATURA AŞIM" in s.upper():
                fatura_asim = s
                break
        
        if not fatura_asim:
            raise Exception("FATURA AŞIM sayfası bulunamadı!")
        
        print(f"📊 Okunan sayfa: {fatura_asim}")
        
        # Sayfayı oku - header=None ile oku ki tüm satırları görelim
        df_raw = pd.read_excel(dosya_yolu, sheet_name=fatura_asim, header=None)
        
        # Başlık satırını bul (GSM, KULLANICI vb. içeren satır)
        baslik_satiri = None
        for i in range(min(10, len(df_raw))):
            satir = df_raw.iloc[i].astype(str).str.upper().tolist()
            satir_str = ' '.join(satir)
            if any(x in satir_str for x in ['GSM', 'NUMARSAI', 'NUMARA', 'KULLANICI']):
                baslik_satiri = i
                break
        
        if baslik_satiri is None:
            raise Exception("Başlık satırı bulunamadı!")
        
        print(f"✅ Başlık satırı: {baslik_satiri + 1}. satır")
        
        # Doğru başlıklarla sayfayı tekrar oku
        df = pd.read_excel(dosya_yolu, sheet_name=fatura_asim, header=baslik_satiri)
        
        # Sütun isimlerini temizle
        df.columns = [str(col).strip().upper() for col in df.columns]
        print(f"📋 Sütunlar: {df.columns.tolist()}")
        
        # Sütunları tam olarak eşleştir
        gsm_col = None
        for col in df.columns:
            if 'GSM' in col or 'NUMARSAI' in col or 'NO1' in col:
                gsm_col = col
                break
        
        kullanici_col = None
        for col in df.columns:
            if 'KULLANICI' in col:
                kullanici_col = col
                break
        
        departman_col = None
        for col in df.columns:
            if 'DEPARTMAN' in col:
                departman_col = col
                break
        
        tutar_col = None
        for col in df.columns:
            if 'DETAY TUTAR' in col or 'TUTAR' in col:
                tutar_col = col
                break
        
        aciklama_col = None
        for col in df.columns:
            if 'FATURA KALEMI' in col or 'KALEM' in col:
                aciklama_col = col
                break
        
        tip_col = None
        for col in df.columns:
            if 'TIP AÇIKLAMASI' in col or 'TIP' in col:
                tip_col = col
                break
        
        print(f"✅ Bulunan sütunlar:")
        print(f"   - GSM: {gsm_col}")
        print(f"   - Kullanıcı: {kullanici_col}")
        print(f"   - Departman: {departman_col}")
        print(f"   - Tutar: {tutar_col}")
        print(f"   - Açıklama: {aciklama_col}")
        print(f"   - Tip: {tip_col}")
        
        # Verileri topla - SADECE GERÇEK AŞIMLAR
        kullanicilar = {}
        
        for idx, row in df.iterrows():
            try:
                # GSM
                if pd.isna(row[gsm_col]):
                    continue
                    
                gsm = str(row[gsm_col]).strip()
                if gsm in ['#N/A', 'nan', 'None', '']:
                    continue
                
                # 532 ile başlayan GSM'leri al
                if not gsm.startswith('532'):
                    continue
                
                # Tutar
                if pd.isna(row[tutar_col]):
                    continue
                    
                try:
                    tutar = float(row[tutar_col])
                except:
                    tutar = 0
                
                # Sadece pozitif tutarları al
                if tutar <= 0:
                    continue
                
                # Kullanıcı
                kullanici = ""
                if kullanici_col and pd.notna(row[kullanici_col]):
                    kullanici = str(row[kullanici_col]).strip()
                
                # Departman
                departman = ""
                if departman_col and pd.notna(row[departman_col]):
                    departman = str(row[departman_col]).strip()
                
                # Açıklama (Fatura Kalemi)
                aciklama = ""
                if aciklama_col and pd.notna(row[aciklama_col]):
                    aciklama = str(row[aciklama_col]).strip()
                
                # Tip açıklaması
                tip = ""
                if tip_col and pd.notna(row[tip_col]):
                    tip = str(row[tip_col]).strip()
                
                # =================================================================
                # FİLTRELEME: Sadece GERÇEK AŞIMLARI al, paket içi kullanımları atla
                # =================================================================
                
                # Atlanacak kelimeler (paket içi kullanımlar)
                atlanacak_kelimeler = [
                    'HER SEY DAHIL', 'HER ŞEY DAHİL', 'PASAPORT',
                    'TARIFE UCRETI', 'TARİFE ÜCRETİ',
                    'TEKRARLAYAN UCRETLER',
                    'DURDURMA UCRETI', 'DURDURMA',
                    'TK YILLIK KULLANIM UCRETI',
                    'YILLIK KULLANIM',
                    'VERGI', 'KDV', 'OIV'
                ]
                
                # Açıklama ve tip'i birleştirerek kontrol et
                kontrol_text = (aciklama + " " + tip).upper()
                
                # Paket içi mi kontrol et
                paket_ici = False
                for kelime in atlanacak_kelimeler:
                    if kelime in kontrol_text:
                        paket_ici = True
                        break
                
                # Sadece paket dışı aşımları al
                if not paket_ici:
                    if gsm not in kullanicilar:
                        kullanicilar[gsm] = {
                            'gsm': gsm,
                            'kullanici': kullanici,
                            'departman': departman,
                            'toplam': 0,
                            'aciklamalar': []
                        }
                    
                    # Tutarı ekle
                    kullanicilar[gsm]['toplam'] += tutar
                    
                    # Açıklamayı ekle (eğer varsa ve daha önce eklenmemişse)
                    if aciklama and len(aciklama) > 3:
                        if aciklama not in kullanicilar[gsm]['aciklamalar']:
                            kullanicilar[gsm]['aciklamalar'].append(aciklama)
                    
            except Exception as e:
                print(f"⚠️ Satır {idx+2} işlenirken hata: {e}")
                continue
        
        print(f"✅ Toplam {len(kullanicilar)} GSM'de GERÇEK AŞIM bulundu")
        
        # GUI için veri hazırla
        veri_list = []
        toplam_tutar = 0
        yuksek_sayi = 0
        
        for gsm, bilgi in kullanicilar.items():
            if bilgi['toplam'] > 0:
                toplam_tutar += bilgi['toplam']
                
                if bilgi['toplam'] > limit:
                    yuksek_sayi += 1
                    sonuc = "YÜKSEK AŞIM"
                else:
                    sonuc = "Normal"
                
                # Kullanıcı adı yoksa oluştur
                if not bilgi['kullanici'] or bilgi['kullanici'] in ['nan', 'None', '']:
                    bilgi['kullanici'] = f"KULLANICI_{gsm[-4:]}"
                else:
                    bilgi['kullanici'] = bilgi['kullanici'].replace('KULLANICI ', '')
                
                # Departman yoksa
                if not bilgi['departman'] or bilgi['departman'] in ['nan', 'None', '']:
                    bilgi['departman'] = "BELİRTİLMEMİŞ"
                else:
                    bilgi['departman'] = bilgi['departman'].replace('DEBARTMAN', 'DEPARTMAN')
                
                # Açıklamaları birleştir (en fazla 3 tane)
                if bilgi['aciklamalar']:
                    aciklama_text = ", ".join(bilgi['aciklamalar'][:3])
                else:
                    aciklama_text = "Paket dışı aşım"
                
                veri_list.append({
                    'GSM NUMARASI': gsm,
                    'KULLANICI': bilgi['kullanici'],
                    'DEPARTMAN': bilgi['departman'],
                    'TUTAR': bilgi['toplam'],
                    'ANALİZ SONUCU': sonuc,
                    'NEDEN': aciklama_text
                })
        
        # DataFrame oluştur ve sırala
        df_sonuc = pd.DataFrame(veri_list)
        if not df_sonuc.empty:
            df_sonuc = df_sonuc.sort_values(by='TUTAR', ascending=False)
        
        # Excel'e kaydet
        with pd.ExcelWriter(kayit_yolu, engine='openpyxl') as writer:
            # Ana rapor
            df_sonuc.to_excel(writer, sheet_name='ANALİZ', index=False)
            
            # Detaylı aşım raporu
            detay_list = []
            for gsm, bilgi in kullanicilar.items():
                for aciklama in bilgi['aciklamalar']:
                    detay_list.append({
                        'GSM': gsm,
                        'KULLANICI': bilgi['kullanici'],
                        'DEPARTMAN': bilgi['departman'],
                        'AŞIM TUTARI': bilgi['toplam'],
                        'AÇIKLAMA': aciklama
                    })
            
            if detay_list:
                df_detay = pd.DataFrame(detay_list)
                df_detay.to_excel(writer, sheet_name='AŞIM DETAY', index=False)
        
        print(f"\n✅ Rapor kaydedildi: {kayit_yolu}")
        print(f"💰 Toplam aşım tutarı: {toplam_tutar:.2f} TL")
        print(f"👤 Toplam {len(df_sonuc)} kullanıcı (GERÇEK AŞIM YAPANLAR)")
        print(f"⚠️ Yüksek aşım: {yuksek_sayi} adet")
        
        # Açıklamaları göster
        if len(df_sonuc) > 0:
            print("\n📝 GERÇEK AŞIM NEDENLERİ (örnek):")
            for i in range(min(5, len(df_sonuc))):
                row = df_sonuc.iloc[i]
                print(f"\n   {row['KULLANICI']} ({row['GSM NUMARASI']}):")
                print(f"   💰 Tutar: {row['TUTAR']:.2f} TL")
                print(f"   📋 Neden: {row['NEDEN']}")
        
        return {
            "toplam_kayit": len(df_sonuc),
            "yuksek_fatura": yuksek_sayi,
            "toplam_tutar": toplam_tutar,
            "tablo_verisi": df_sonuc,
            "departman_ozeti": df_sonuc.groupby('DEPARTMAN')['TUTAR'].sum().to_dict() if not df_sonuc.empty else {}
        }
        
    except Exception as e:
        print(f"❌ HATA: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "toplam_kayit": 0,
            "yuksek_fatura": 0,
            "toplam_tutar": 0,
            "tablo_verisi": pd.DataFrame(columns=['GSM NUMARASI', 'KULLANICI', 'DEPARTMAN', 'TUTAR', 'ANALİZ SONUCU', 'NEDEN']),
            "departman_ozeti": {}
        }

print("✅ analiz_motoru (SADECE GERÇEK AŞIMLAR) yüklendi")