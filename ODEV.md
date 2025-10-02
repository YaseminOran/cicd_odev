# 🎓 CI/CD ve MLOps Ödevi - Iris Classification

## 📋 Ödev Açıklaması
Bu ödevde **CI/CD (Continuous Integration/Continuous Deployment)** süreçlerini öğrenecek ve bir Machine Learning projesinde uygulayacaksınız. Iris flower classification projesi üzerinde çalışarak modern MLOps pratiklerini deneyimleyeceksiniz.

## 🎯 Öğrenme Hedefleri
- [ ] Git branching stratejilerini öğrenmek
- [ ] CI/CD pipeline'larını anlamak ve çalıştırmak
- [ ] Docker containerization kavramlarını uygulamak
- [ ] GitHub Actions ile otomatik test ve deployment süreçlerini deneyimlemek
- [ ] MLOps best practices'lerini öğrenmek

## 📚 Gereksinimler
- Git ve GitHub hesabı
- Docker Desktop kurulu olması
- Python 3.11+ kurulu olması
- VS Code veya benzeri text editor

---

## 🚀 Görev 1: Proje Hazırlığı (15 puan)

### 1.1 Repo Clone ve Branch Oluşturma
```bash
# Öğretmeninizin ana repo'sunu clone edin
git clone https://github.com/YaseminOran/ci_cd_surecleri_odev.git
cd ci_cd_surecleri_odev

# Kendi branch'inizi oluşturun (adınızı kullanın)
git checkout -b [ADINIZ]-cicd
# Örnek: git checkout -b mehmet-ali-cicd
# Örnek: git checkout -b ayse-yilmaz-cicd

# Branch'inizi remote'a push edin
git push -u origin [ADINIZ]-cicd
```

### 1.2 Kişisel README Oluşturma
**`README_[ADINIZ].md`** dosyası oluşturun (örnek: `README_mehmet-ali.md`) ve aşağıdaki bölümleri ekleyin:

```markdown
# Iris Classification CI/CD Projesi

## 👤 Öğrenci Bilgileri
- **Ad Soyad:** [Adınız Soyadınız]
- **Tarih:** [Bugünün tarihi]
- **Branch:** [ADINIZ]-cicd

## 📖 Proje Açıklaması
[Projenin ne yaptığını kısaca açıklayın]

## 🛠️ Kullanılan Teknolojiler
- Python 3.11
- Flask
- scikit-learn
- Docker
- GitHub Actions
- [Diğer teknolojiler...]

## 🏗️ Kurulum
[Kurulum adımlarını yazın]

## 🧪 Testler
[Test komutlarını yazın]

## 🐳 Docker
[Docker kullanım talimatları]

## 📊 Sonuçlar
[CI/CD çalışma sonuçlarınızı buraya yazacaksınız]
```

---

## 🚀 Görev 2: Mevcut Dosyaları İnceleme (20 puan)

### 2.1 Requirements Dosyalarını İnceleme
Mevcut dosyaları kontrol edin ve README'nizde analiz edin:
- **`config/requirements.txt`** - Production dependencies
- **`config/requirements-dev.txt`** - Development dependencies

### 2.2 Proje Yapısını Anlama
Aşağıdaki dosyaları inceleyin ve README'nizde kısaca açıklayın:
- `src/app.py` - Flask API uygulaması
- `src/iris_model.py` - ML model sınıfı
- `src/utils.py` - Yardımcı fonksiyonlar
- `tests/` - Test dosyaları
- `Dockerfile` - Container tanımı
- `docker-compose.yml` - Geliştirme ortamı

---

## 🚀 Görev 3: CI/CD Pipeline'ları Çalıştırma (35 puan)

### 3.1 Test Workflow Çalıştırma
```bash
# Değişikliklerinizi commit edin
git add .
git commit -m "feat: Add README and requirements files"
git push origin [ADINIZ]-cicd

# GitHub'da ana repo'ya Pull Request oluşturun (main branch'e)
# ⚠️ DİKKAT: PR'ı merge etmeyin, sadece değerlendirme için!
# Test workflow'unun çalışmasını bekleyin
```

### 3.2 CI Pipeline Test Etme
1. **Pull Request oluşturun** main branch'e
2. **GitHub Actions** sekmesinde pipeline'ların çalışmasını izleyin
3. **Test sonuçlarını** screenshot'ını alın
4. **Başarısız testler** varsa düzeltin

### 3.3 Sonuçları Kaydetme
README.md dosyanızın **📊 Sonuçlar** bölümüne ekleyin:

```markdown
## 📊 CI/CD Sonuçları

### Test Workflow Sonuçları
- ✅ Quick Tests: [BAŞARILI/BAŞARISIZ]
- ✅ Docker Test: [BAŞARILI/BAŞARISIZ]  
- ✅ Compose Test: [BAŞARILI/BAŞARISIZ]

### CI Pipeline Sonuçları
- ✅ Test ve Kod Kalitesi: [BAŞARILI/BAŞARISIZ]
- ✅ Docker Build Test: [BAŞARILI/BAŞARISIZ]
- ✅ Güvenlik Taraması: [BAŞARILI/BAŞARISIZ]
- ✅ Model Validation: [BAŞARILI/BAŞARISIZ]

### Karşılaştığım Sorunlar
[Varsa sorunları ve çözümlerini yazın]

### Öğrendiklerim
[CI/CD süreçlerinden öğrendiklerinizi yazın]
```

---

## 🚀 Görev 4: Docker Çalıştırma (20 puan)

### 4.1 Docker Build
```bash
# Docker image build edin
docker build -t iris-classifier-[ADINIZ] .

# Image'ın başarıyla oluştuğunu kontrol edin
docker images | grep iris-classifier
```

### 4.2 Docker Run
```bash
# Container'ı çalıştırın
docker run -d --name iris-app-[ADINIZ] -p 5000:5000 iris-classifier-[ADINIZ]

# Container'ın çalıştığını kontrol edin
docker ps

# API'yi test edin
curl http://localhost:5000/health
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}'
```

### 4.3 Docker Compose
```bash
# Docker Compose ile çalıştırın
docker-compose up -d iris-api

# Servisleri kontrol edin
docker-compose ps

# Logları inceleyin
docker-compose logs iris-api

# Temizlik
docker-compose down
```

---

## 🚀 Görev 5: Rapor ve Sunum (10 puan)

### 5.1 Kişisel README Tamamlama
README_[ADINIZ].md dosyanızı tamamlayın ve aşağıdaki konuları ekleyin:

```markdown
## 🔍 CI/CD Analizi

### GitHub Actions Workflow'ları
[Hangi workflow'ların ne işe yaradığını açıklayın]

### Docker Containerization
[Docker'ın avantajlarını ve kullanım deneyiminizi yazın]

### MLOps Best Practices
[Projede gördüğünüz MLOps pratiklerini listeleyin]

## 💡 İyileştirme Önerileri
[Projeyi nasıl daha da iyileştirebileceğinizi yazın]

## 🎓 Öğrenme Çıktıları
[Bu ödevden neler öğrendiğinizi yazın]
```

---

## 📤 Teslim Etme

### Final Adımlar
```bash
# Son değişikliklerinizi commit edin
git add .
git commit -m "docs: Complete CI/CD assignment documentation"
git push origin [ADINIZ]-cicd

# Pull Request'inizi güncelleyin
# README.md dosyanızın son halini kontrol edin
```

### Teslim Checklist
- [ ] README_[ADINIZ].md dosyası eksiksiz dolduruldu
- [ ] Mevcut proje dosyaları incelendi ve analiz edildi
- [ ] CI/CD pipeline'ları başarıyla çalıştırıldı
- [ ] Docker build ve run testleri yapıldı
- [ ] Sonuçlar kişisel README'de belgelendi
- [ ] Pull Request oluşturuldu
- [ ] Branch adı doğru formatta ([ADINIZ]-cicd)

---

## 🆘 Yardım ve Kaynaklar

### Faydalı Komutlar
```bash
# Git durumunu kontrol etme
git status
git log --oneline

# Docker debugging
docker logs [CONTAINER_NAME]
docker exec -it [CONTAINER_NAME] /bin/bash

# GitHub Actions loglarını inceleme
# GitHub web interface -> Actions sekmesi
```

### Yaygın Sorunlar ve Çözümleri

**🔴 Docker build başarısız**
- Python versiyonunu kontrol edin
- Requirements.txt dosyasını kontrol edin
- Docker Desktop'ın çalıştığından emin olun

**🔴 Tests başarısız**
- Kod formatını kontrol edin: `black src/ tests/`
- Lint hatalarını düzeltin: `flake8 src/ tests/`
- Import hatalarını kontrol edin

**🔴 GitHub Actions başarısız**
- Actions sekmesinden error loglarını inceleyin
- Dosya path'lerini kontrol edin
- Permissions hatalarını kontrol edin

### İletişim
- Soru sorma zamanları: [Belirtilen saatler]
- Email: [İletişim bilgisi]
- Discord/Slack: [Varsa kanal bilgisi]

---

## 🏆 Değerlendirme Kriterleri

| Görev | Puan | Kriterler |
|-------|------|-----------|
| Proje Hazırlığı | 15 | Branch oluşturma, kişisel README kalitesi |
| Dosya İnceleme | 20 | Proje analizi, mevcut dosyaları anlama |
| CI/CD Pipeline | 35 | Workflow'lar çalışması, sonuç dokumentasyonu |
| Docker | 20 | Build/run başarısı, test sonuçları |
| Rapor | 10 | Analiz kalitesi, öğrenme çıktıları |

**Toplam: 100 puan**

### Bonus Puanlar (+10)
- [ ] Monitoring/Grafana profile'ını çalıştırma
- [ ] Production environment'ı test etme  
- [ ] Ek test case'leri yazma
- [ ] Security scan sonuçlarını analiz etme

---

**📅 Teslim Tarihi:** [Tarihi belirtin]
**📍 Teslim Yeri:** GitHub Pull Request

**🎯 Başarılar! CI/CD dünyasına hoş geldiniz!** 🚀