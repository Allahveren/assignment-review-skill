# assignment-review-skill

[English](README.md)

Kurs tapşırıqlarını yoxlayan skill. Başlanğıc alətlər: Excel, SQL, Power BI, Python, statistika. Heç bir müəllimə, qrupa və ya Drive-a bağlı deyil, hamı üçün eyni işləyir.

## Nə edir

- Hər yoxlamadan əvvəl qrupu, tapşırıq nömrəsini, deadline-ı və sillabusu soruşur.
- 10 ballıq sistemlə qiymətləndirir (hər vərəq 1 / 0.5 / 0), nəticələri Doğru, Xəbərdarlıq və Səhv kimi ayırır.
- Gec və göndərməyən işləri qeyd edir, köçürmə və AI şübhəsini qiymətləndirir (bal avtomatik kəsilmir).
- 3 vərəqli Excel hesabatı və qısa Classroom rəyi hazırlayır. Müəllimin təsdiqi olmadan heç nə dərc edilmir.
- Növbəti sessiya üçün suallar hazırlayır.

## Fayllar

- `SKILL.md` - skill-in özü (yalnız ingiliscə, AI bunu oxuyur). Skill müəllimdən hansı dildə işləməyi soruşur və seçimi yerli yaddaşda saxlayır.
- `docs/RULES.az.md` - eyni qaydalar Azərbaycan dilində, insanlar üçün. Skill bunu oxumur.
- `examples/` - hər alət üçün 6 uydurma tələbəli nümunə şəkillər, ingilis və Azərbaycan dillərində.
- `.gitignore` - yerli `yaddas/` qovluğunu və tələbə fayllarını repo-dan kənarda saxlayır.

## Quraşdırma

`SKILL.md` faylını alətinizin skill qovluğuna `assignment-review/SKILL.md` kimi qoyun (Claude Code üçün: `~/.claude/skills/assignment-review/`).

## Yaddaş

İlk istifadədə skill işçi qovluqda `yaddas/` qovluğu yaradır: tələbə tarixçəsi, rubrika bankı, müəllimin üslubu. O, yalnız sizin kompüterinizdə qalır və git-ignore edilib. Tələbə adı, bal, email və fayl linkini heç vaxt commit etməyin.

## Nümunələr (uydurma tələbələr)

Hər alət üçün 6 tələbəli "Ümumi icmal" vərəqi:

| Excel | SQL |
|---|---|
| ![Excel](examples/sample_excel_az.png) | ![SQL](examples/sample_sql_az.png) |

| Power BI | Python |
|---|---|
| ![Power BI](examples/sample_powerbi_az.png) | ![Python](examples/sample_python_az.png) |
