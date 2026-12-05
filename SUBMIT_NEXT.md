# SUBMIT NEXT — Undervisited Radar (Salsa)

Bounty: `u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4`
"Undervisited Radar: Rank the Next Roblox Breakout", $500, 15 tempat.
Tutup: 7 Des 2026 03:00 WIB. Blind R2 cutoff: 6 Des 05:12 WIB.

## Status: SIAP SUBMIT (menunggu parent: buat repo GitHub via browser + push + submit)

- Grade-local: **13/13 lolos, 100/100 poin dev** (ex1 1.000; p01–p09
  0.509–0.765; p10–p12 1.000 empty). LOOCV 12/12, rerata 0.740.
- Kit check: 5 passed, 0 failed (16 skip = cek transkrip site-side;
  5 checked at submission = urusan parent di bawah).
- Sandbox-sim (nobody, `python3 -P -s /bot/main.py`): LOLOS, 2 run
  byte-identical, cocok grade-manual.
- Runtime 0.06–0.10 s/case (cap 2 s); 340-game max input 0.051 s.
- Judge SolAPI: ronde 1 SKOR 74/100, ronde 2 SKOR 76/100 (tertinggi 76).
  Perbaikan diterapkan setelah diuji: level window pasca-rilis (R1),
  validasi ID/record + tolak NaN (R1), count rule C4 (R2). Semua
  re-verifikasi hijau (grade-local r4 13/13 identik, sandbox-sim 0).

## Judul entry

**Regime-gated multi-signal breakout forecaster — 13/13 dev, practice mean 0.742, LOOCV 12/12, mean 0.740**

## Repo + commit

- Repo rencana: https://github.com/sultanalirfan/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4
- Lokal: /home/hatch/workspace/makefun-salsa/undervisited-radar/repo/
- HEAD commit (final — submit SHA ini):
  - commit 1: `d3bbec888245298d7ada72a34c4bb749c2bdf32e`
    "[Salsa] Regime-gated ensemble forecaster: 13/13 dev, LOOCV 12/12, mean 0.742"
  - commit 2 (code-final): `47866e5ee944c7d4bde41210c64b713c077a9d10`
    "[Salsa] Judge fixes R1+R2: post-release level window, input guards, count rule C4 (13/13 dev, LOOCV 12/12)"
  - commit 3 (docs-only, SUBMIT_NEXT ini): SHA tercantum di laporan akhir Salsa ke koordinator — submit SHA TERBARU dari `git log`.
- JANGAN push dari VM ini (tidak ada remote; parent buat repo GitHub via
  browser lalu push). Repo dibuat SETELAH opening (4 Des 02:38 UTC) —
  syarat repo_created_after_open terpenuhi bila parent buat sekarang.
- `.makefun/owner.json` sudah ada di repo (wallet
  6v29CQsYNs1Bwm7gMuw6PdaQKcudoazAKgDnAvvqNQpY) sebagai pengaman klaim.
- GitHub About wajib diisi parent di repo baru: website make.fun +
  topic `makefun` (cek `repo_about`).

## Recording

- Recording ID: `01a24461-97d4-70f4-b24b-fee93ca39252` (sealed; koordinator
  menulis muse-usage sebelum seal). JANGAN hapus/ubah pesan sesi.
- Submit memakai recording ini (form field `recording_ids`).

## Langkah submit (parent, dari dalam kit yang sudah di-unpack)

```bash
cd /home/hatch/workspace/makefun-salsa/undervisited-radar/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit
# 1. Buat repo GitHub sultanalirfan/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4 via browser,
#    isi About (website make.fun, topic makefun), push commit HEAD.
# 2. Cek kuota dulu:
node cli/makefun.mjs status
# 3. Submit (keypair = wallet Salsa di ~/.makefun/keypairs/make.fun.json):
node cli/makefun.mjs submit --competition u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4 \
  --recording 01a24461-97d4-70f4-b24b-fee93ca39252 \
  --repo-url https://github.com/sultanalirfan/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4 \
  --commit <SHA-commit-final> \
  --title "Regime-gated multi-signal breakout forecaster — 13/13 dev, practice mean 0.742, LOOCV 12/12, mean 0.740" \
  --repo /home/hatch/workspace/makefun-salsa/undervisited-radar/repo \
  --keypair ~/.makefun/keypairs/make.fun.json
# 4. Verifikasi: node cli/makefun.mjs status --submission <id>
```

## Kuota

- Max 5 submit/hari per akun (Force_Last: submit terbaru yang dihitung).
  Sisa hari ini: **5/hari tersisa** (belum ada submit Salsa hari ini untuk
  bounty ini; 2 submit Dewan lain — Gita R3 09:11 WIB, Sinta 08:03 WIB —
  memakai akun mereka sendiri).
- Blind R2 cutoff 6 Des 05:12 WIB: submit sebelum itu agar masuk ronde 2.
  Bila satu submit gagal/dev grade aneh, masih ada kuota untuk perbaikan.

## Yang masih kurang untuk submit

- [ ] Repo GitHub dibuat + About terisi (parent, via browser)
- [ ] Commit final di-push (parent)
- [ ] Submit via CLI di atas (parent) + catat submission id
- [ ] (opsional) Bila judge ronde 2 menemukan perbaikan material, Salsa
      commit perbaikan + re-verifikasi grade-local sebelum submit.
      Bila tidak, commit final = docs + owner.json saja.
- Tidak ada yang kurang dari sisi kode: semua gate hijau.
