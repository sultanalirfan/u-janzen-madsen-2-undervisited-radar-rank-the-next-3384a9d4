# TEST RESULTS — Undervisited Radar (Salsa)

Bounty: `u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4`.
Semua tes dijalankan 5 Des 2026 di VM (Python 3.12.3, Node v24.22.1;
grader: Python 3.13 / Node 22 — kode stdlib-only agar aman).
Skrip tes: `analysis/grade_manual.py`, `analysis/maxsize_test.py`,
`analysis/analyze*.py` (analisis), `analysis/solapi_alt.py` (triase
draf SolAPI).

## A. Grade-local manual, run r1 (2026-12-05 ~11:50 WIB)

`python3 grade_manual.py r1` → main.py per case + checker kit
`node examples/reference/checker/pack/main.ts`.

```
ex1: score 1.0000, bar 1: pass | +4 pts | 0.06s | {"ranked": ["g114"]}
p01: score 0.6131, bar 0.4: pass | +8 pts | 0.06s | {"ranked": ["g45301", "g61486"]}
p02: score 0.6131, bar 0.4: pass | +8 pts | 0.09s | {"ranked": ["g59995", "g30999"]}
p03: score 0.7654, bar 0.4: pass | +8 pts | 0.06s | {"ranked": ["g60072", "g33998"]}
p04: score 0.5087, bar 0.4: pass | +8 pts | 0.10s | {"ranked": ["g22937", "g93164", "g93851"]}
p05: score 0.6367, bar 0.4: pass | +8 pts | 0.06s | {"ranked": ["g53640", "g70374", "g58141", "g82626"]}
p06: score 0.5857, bar 0.4: pass | +8 pts | 0.06s | {"ranked": ["g13643", "g30221", "g24556", "g50733", "g18287"]}
p07: score 0.7066, bar 0.4: pass | +8 pts | 0.06s | 10 picks
p08: score 0.7574, bar 0.4: pass | +8 pts | 0.07s | 10 picks
p09: score 0.7183, bar 0.4: pass | +8 pts | 0.07s | 10 picks
p10: score 1.0000, bar 0.4: pass | +8 pts | 0.06s | {"ranked": []}
p11: score 1.0000, bar 0.4: pass | +8 pts | 0.09s | {"ranked": []}
p12: score 1.0000, bar 0.4: pass | +8 pts | 0.06s | {"ranked": []}
TOTAL: 13/13 passed, 100/100 dev points
```

## B. Grade-local manual, run r2 (ulangan, determinisme)

`python3 grade_manual.py r2` → **13/13 passed, 100/100 dev points** lagi.
`diff -r out-r1 out-r2` → kosong (byte-identical).
Empat case (ex1, p01, p07, p12) dijalankan ulang dengan
`PYTHONHASHSEED=12345` → output identik dengan r1.

## B2. Grade-local manual, run r3 (setelah perbaikan judge R1) dan r4 (setelah perbaikan judge R2)

- r3 (level window pasca-rilis + validasi ID/record + tolak NaN):
  **13/13 passed, 100/100 dev points**, skor per case IDENTIK dengan r1.
- r4 (count rule C4: hot = max(lr>0,15 & level>=10, visits+30×level>=100k)):
  **13/13 passed, 100/100 dev points**, skor per case IDENTIK dengan r1.
- Sandbox-sim diulang setelah r4: SIM-EXIT=0 (lihat §F).

## C. Runtime ukuran maksimum

`python3 maxsize_test.py`: snapshot sintetis 340 game (maksimum aturan),
seed tetap 20261205.
```
trial 0: rc=0 0.051s
trial 1: rc=0 0.052s
trial 2: rc=0 0.051s
OK: 2 picks, all eligible+unique, best time 0.051s (cap 2s)
```

## D. Analisis practice (jalan menuju desain final)

| ronde | temuan utama | hasil |
|---|---|---|
| analyze.py | baseline naif (ratio/last-day, 10 pick) | rerata 0.04–0.08 — gagal total; pick count salah |
| analyze2.py | regime gate + pick count = #breakout; combo2 | 9/12 (oracle-k), p01 tetap 0.00 |
| analyze4.py | fitur robust anti-spike + grid search | 10/12 (hot15-k), 11/12 (oracle-k) |
| analyze5.py | proyeksi ter-capped + launch lr=0 | **12/12**, rerata 0.708 |
| analyze6b.py | grid 1.728 param; LOOCV | **12/12, LOOCV 12/12, rerata 0.730** |
| analyze7.py | LOOCV per k-scale | k-scale 0.5 menang (0.740) |
| analyze8.py | k-rule regime-aware vs flat | scale0.5 = piece05, LOOCV 0.740 — dipilih scale0.5 (lebih sederhana) |
| solapi_alt.py | draf formula SolAPI Max, diuji apa adanya | rerata 0.515, **5/12 — DITOLAK** |

Sinyal regime (12 practice): minggu tanpa-breakout drift3 ∈
[-0.02, +0.05] & established-drift ∈ [-0.15, -0.12]; minggu breakout
drift3 ≥ +0.14 & established-drift ≥ -0.02. Pemisahan bersih.
Median breakout vs non-breakout: lr 0.162 vs 0.001; level last-3 600 vs
115; session 17.1 vs 12.9 menit; days 22.5 vs 33.

## E. Kit check resmi

`node cli/makefun.mjs check --kit . --repo <repo>` @ commit d3bbec8:
**5 passed, 0 failed**, 16 skipped (cek transkrip, site-side),
5 checked at submission (repo_public, repo_owner, repo_created_after_open,
commit_in_repo, duplicate_snapshot — parent). Lolos: competition_open,
snapshot (6 files, 22.113 bytes), license_osi (SPDX MIT), entrypoint
(main.py → python3.13), entry_source (semua source text). Tanpa API key.

## F. Sandbox-sim

`bash analysis/sandbox_sim.sh` → **SIM-EXIT=0**:
ex1/p01/p07/p10 masing-masing exit 0 sebagai user `nobody`
(`python3 -P -s /bot/main.py`), 2 run byte-identical, cocok dengan
grade-manual; p07 tanpa env identik; /bot read-only untuk nobody
(main.py 444, touch ditolak). Artefak /bot, /input, /output dibersihkan.

## G. Judge SolAPI

- Ronde 1 (max, gpt-6.1-sol): **SKOR 74/100**, 34 kelemahan. Yang
  diterapkan setelah diuji: level window pasca-rilis (V2, dampak
  practice NOL) + validasi ID/record + tolak NaN. Yang ditolak dengan
  bukti: spike-run guard (0,427 / 3-12) dan lantai proyeksi
  visits-dependent (NOL di practice, melunakkan penalti game mati).
  Judul diganti ke "multi-signal" + kedua mean eksplisit.
  Re-verifikasi: grade-local r3 13/13 identik, sandbox-sim SIM-EXIT=0.
  Detail lengkap: GATE-EVIDENCE.md §9.
- Ronde 2 (max, gpt-6.1-sol): **SKOR 76/100** (naik dari 74). Yang
  diterapkan setelah diuji: count rule C4 (hot = max(lr>0,15 &
  level>=10, visits+30×level>=100k)) — memperbaiki 2 kegagalan
  sintetis (flat launch 0,359→0,727; weak launch tidak lagi
  menggelembungkan k), dampak practice NOL. Yang ditolak dengan bukti:
  C1 level>=150 (0,689), C3 hot=proj>0 (0,622), V4 calendar-first
  (0,739, p09 turun), V5/V6 (NOL — tidak diterapkan). Re-verifikasi:
  grade-local r4 13/13 identik, sandbox-sim SIM-EXIT=0.
  Detail lengkap: GATE-EVIDENCE.md §9.
