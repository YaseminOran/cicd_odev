# 🔧 Repo Yönetimi Rehberi - Öğretmen İçin

## 📋 Ödev Öncesi Hazırlık

### 1. Repo Ayarları
```bash
# Branch protection kuralları (GitHub web interface)
Settings → Branches → Add rule
- Branch name pattern: main
- ✅ Require pull request reviews before merging
- ✅ Dismiss stale PR reviews when new commits are pushed
- ✅ Require status checks to pass before merging
- ✅ Require branches to be up to date before merging
```

### 2. GitHub Actions Permissions
```bash
# Settings → Actions → General
- ✅ Allow all actions and reusable workflows
- Workflow permissions: Read and write permissions
- ✅ Allow GitHub Actions to create and approve pull requests
```

### 3. Öğrencilere Repo Linki Verme
```bash
# Öğrencilere vereceğiniz link:
https://github.com/[KULLANICI_ADI]/[REPO_ADI]

# Clone komutu:
git clone https://github.com/[KULLANICI_ADI]/[REPO_ADI].git
```

## 🎓 Ödev Süreci Yönetimi

### 1. Öğrenci Branch'lerini İzleme
```bash
# Yeni branch'leri görmek için
git fetch --all
git branch -r | grep öğrenci-ismi

# Veya GitHub web interface:
# Code → Branches sekmesi
```

### 2. Pull Request'leri İzleme
```bash
# GitHub web interface:
# Pull Requests sekmesi
# Her öğrenci için ayrı PR göreceksiniz

# Terminal'den:
gh pr list --state all | grep öğrenci-ismi
```

### 3. CI/CD Sonuçlarını Toplu Görme
```bash
# GitHub → Actions sekmesi
# Filter: branch:öğrenci-ismi-*
# Her öğrencinin workflow sonuçlarını görebilirsiniz
```

## 📊 Değerlendirme Süreci

### 1. Hızlı Toplu Kontrol
```bash
# Script oluşturun: check_all_students.sh
#!/bin/bash

echo "🎓 Öğrenci Ödevleri Kontrol Başlıyor..."

for branch in $(git branch -r | grep "\-cicd" | sed 's/origin\///'); do
    echo "===================="
    echo "📝 Branch: $branch"
    
    git checkout $branch 2>/dev/null
    
    # README kontrolü
    if [ -f "README.md" ]; then
        echo "✅ README.md var"
        # Öğrenci bilgilerini kontrol et
        if grep -q "Öğrenci No:" README.md; then
            echo "✅ Öğrenci bilgileri var"
        else
            echo "❌ Öğrenci bilgileri eksik"
        fi
    else
        echo "❌ README.md yok"
    fi
    
    # Requirements kontrolü
    if [ -f "config/requirements-dev.txt" ]; then
        echo "✅ requirements-dev.txt var"
    else
        echo "❌ requirements-dev.txt yok"
    fi
    
    echo ""
done

git checkout main
echo "🎯 Kontrol tamamlandı!"
```

### 2. GitHub CLI ile Toplu PR Kontrolü
```bash
# GitHub CLI kurulu ise:
gh pr list --state all --json number,title,author,headRefName | \
jq '.[] | select(.headRefName | startswith("öğrenci-ismi")) | {number, title, author: .author.login, branch: .headRefName}'
```

### 3. Actions Sonuçlarını API ile Alma
```bash
# GitHub API ile workflow runs
curl -H "Authorization: token YOUR_TOKEN" \
     -H "Accept: application/vnd.github.v3+json" \
     https://api.github.com/repos/OWNER/REPO/actions/runs | \
jq '.workflow_runs[] | select(.head_branch | startswith("öğrenci-ismi")) | {branch: .head_branch, status: .status, conclusion: .conclusion}'
```

## 🧹 Ödev Sonrası Temizlik

### 1. Başarılı Branch'leri Saklama
```bash
# Başarılı öğrenci branch'lerini tag'leyerek saklayın
for branch in $(git branch -r | grep "\-cicd" | sed 's/origin\///'); do
    git checkout $branch
    git tag "odev-2024-$branch"
    git push origin "odev-2024-$branch"
done
```

### 2. Branch'leri Temizleme
```bash
# Ödev bittikten sonra branch'leri silebilirsiniz
git branch -r | grep öğrenci-ismi | sed 's/origin\///' | while read branch; do
    git push origin --delete $branch
done

# Veya GitHub web interface'den:
# Branches → View all branches → Delete
```

### 3. PR'ları Kapatma
```bash
# GitHub CLI ile:
gh pr list --state open | grep "\-cicd" | awk '{print $1}' | while read pr; do
    gh pr close $pr --comment "Ödev değerlendirmesi tamamlandı. Teşekkürler!"
done
```

## 📈 İstatistik ve Analiz

### 1. Başarı Oranları
```bash
# Actions başarı oranı script'i
#!/bin/bash

total=0
success=0

for branch in $(git branch -r | grep "\-cicd" | sed 's/origin\///'); do
    total=$((total + 1))
    
    # Son workflow run'ının durumunu kontrol et
    status=$(gh run list --branch $branch --limit 1 --json conclusion -q '.[0].conclusion')
    
    if [ "$status" = "success" ]; then
        success=$((success + 1))
        echo "✅ $branch: SUCCESS"
    else
        echo "❌ $branch: $status"
    fi
done

echo ""
echo "📊 SONUÇLAR:"
echo "Toplam öğrenci: $total"
echo "Başarılı: $success"
echo "Başarı oranı: $(( success * 100 / total ))%"
```

### 2. Yaygın Hatalar Analizi
```bash
# Yaygın hataları bul
echo "🔍 Yaygın Hatalar:"
echo "=================="

missing_readme=0
missing_requirements=0

for branch in $(git branch -r | grep "\-cicd" | sed 's/origin\///'); do
    git checkout $branch 2>/dev/null
    
    [ ! -f "README.md" ] && missing_readme=$((missing_readme + 1))
    [ ! -f "config/requirements-dev.txt" ] && missing_requirements=$((missing_requirements + 1))
done

echo "README.md eksik: $missing_readme öğrenci"
echo "requirements-dev.txt eksik: $missing_requirements öğrenci"

git checkout main
```

## 🔄 Gelecek Dönem için Notlar

### İyileştirme Önerileri
- [ ] Ödev teslim tarihi öncesi otomatik hatırlatma sistemi
- [ ] GitHub Issues ile öğrenci sorularını takip etme
- [ ] Ödev template'ini GitHub template repository yapma
- [ ] Otomatik değerlendirme bot'u geliştirme

### Template Repository Oluşturma
```bash
# Bir sonraki dönem için bu repo'yu template yapabilirsiniz:
# GitHub → Settings → Template repository ✅
# Öğrenciler "Use this template" ile kendi repo'larını oluşturabilir
```

## 🆘 Acil Durum Yönetimi

### Öğrenci Branch'i Bozuldu
```bash
# Main'den yeni branch oluştur
git checkout main
git checkout -b öğrenci-ismi-[NUMARA]-cicd-backup
git push origin öğrenci-ismi-[NUMARA]-cicd-backup

# Öğrenciye yeni branch'i kullanmasını söyleyin
```

### GitHub Actions Limiti Aşıldı
```bash
# Public repo'larda limit yok, ama private repo'da:
# Settings → Billing → Actions minutes
# Gerekirse workflow'ları geçici olarak disable edin
```

### Toplu Sorun Çözme
```bash
# Tüm öğrenci branch'lerinde dosya güncelleme
for branch in $(git branch -r | grep "\-cicd" | sed 's/origin\///'); do
    git checkout $branch
    # Gerekli değişiklikleri yapın
    git add .
    git commit -m "fix: Update by instructor"
    git push origin $branch
done

git checkout main
```