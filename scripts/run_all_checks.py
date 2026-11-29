#!/usr/bin/env python3
"""One command to check everything before you publish or after you change a script:   python scripts/run_all_checks.py
Runs every test suite, the data validator, the v97 health auditor and the site tests. Prints a single PASS/FAIL line per step and exits 1 if any step fails."""
import os, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
STEPS = [('data files are valid and safe', ['scripts/validate_data.py']),
         ('system-wide security, SRI, SW & CI health audit', ['scripts/health_audit.py']),
         ('data scripts', ['scripts/test_scripts.py']),
         ('prospectus pipeline', ['scripts/test_pipeline.py']),
         ('automation', ['scripts/test_automation.py']),
         ('safety layer', ['scripts/test_hardening.py']),
         ('v93 autonomous ops & pathways', ['scripts/test_v93_ops.py']),
         ('v94 UI, CSP, SRI & workflow overhaul', ['scripts/test_v94_overhaul.py']),
         ('v95 screenshot visual & UX regression fixes', ['scripts/test_v95_visual_and_ux_fixes.py']),
         ('v96 unique brand icon, dark badges & live multi-uni APS', ['scripts/test_v96_icon_and_dark_contrast.py']),
         ('v97 full-stack resilience, a11y, SW timeout & CI overhaul', ['scripts/test_v97_full_overhaul.py']),
         ('v98 quick palette, 404/Creator Studio a11y & job POPIA/anti-scam shield', ['scripts/test_v98_hardening_and_ux.py']),
         ('v99 AES-256-GCM encrypted backup UI, print CSS & extended link/SRI monitoring', ['scripts/test_v99_crypto_and_print.py']),
         ('v100 PWA shortcuts, install & offline self-check, release verifier & runbook', ['scripts/test_v100_production_ready.py']),
         ('v101 accessibility comfort controls & defense-in-depth job sanitization', ['scripts/test_v101_a11y_and_defense.py']),
         ('v102 offline .ics calendar exporter, root guard/sw SRI signing & atomic ops', ['scripts/test_v102_ics_and_sri.py']),
         ('v103 study cost estimator, expanded blocklist & technical NSC aliases', ['scripts/test_v103_estimator_and_common.py']),
         ('v104 SA document checklist, atomic catalogue build & edu.za verification', ['scripts/test_v104_checklist_and_atomic.py']),
         ('v106 unified v104+v105 security, POPIA, hash routing & mobile UX', ['scripts/test_v106_unified_security_and_ux.py']),
         ('v110 OCR fallback, progression evidence, community uploads, comparison & learning', ['scripts/test_v110_progression_community.py']),
         ('v112 merged v107+v109+v111, full .github/ workflows & Dark Mode Courses/Fit/Marks', ['scripts/test_v112_merged_dark_and_ci.py']),
         ('v113 hardened learning engine, community anti-scam/XSS shield & workflow gate', ['scripts/test_v113_learning_and_hardening.py']),
         ('v114 POPIA privacy safeguards, OCR stash wipe & learner privacy notice', ['scripts/test_v114_popia_privacy.py']),
         ('v115 adversarial security (NFKC/zero-width bypasses & post-wipe pagehide guard)', ['scripts/test_v115_adversarial_security.py']),
         ('v117 performance & architecture (defer scripts, catalogue cache, i18n fast-path, rAF slider)', ['scripts/test_v117_perf_and_arch.py']),
         ('v118 accessibility & SA language coverage (WCAG labels/dialogs + zu/ss/ts home/nav i18n)', ['scripts/test_v118_a11y_and_i18n.py']),
         ('v119 CI safety, strict CSP zero inline styles & release hardening', ['scripts/test_v119_ci_csp_and_release.py']),
         ('v120 mobile numeric inputs, null-safe marks, subject aria-labels & WhatsApp OG preview', ['scripts/test_v120_ux_polish_and_convergence.py']),
         ('v121 Shared PC / Class Mode, marksSignature fix & 7 SA languages (Sesotho + isiXhosa)', ['scripts/test_v121_class_mode_and_languages.py']),
         ('v122 real-phone screenshot fixes (light-mode select contrast, real counts, auto SA job URLs, compact dock)', ['scripts/test_v122_real_phone_ux_fixes.py']),
         ('v123 live per-university qualifying course counts & match-sorted institutions', ['scripts/test_v123_uni_match_counts.py']),
         ('v124 all 11 written SA languages, Only-Where-I-Match filter & clean print CSS', ['scripts/test_v124_all_11_languages_and_match_filter.py']),
         ('v125 Turn 1 B4/B8/B9 fixes (explicit checkboxes, docked Jump/Help, 2-screen Top, stacked Plan cards)', ['scripts/test_v125_b4_b8_b9_quick_wins.py']),
         ('v126 Turn 2 single sources of truth (B5 counts/fees, B6 getTrust, B10 81-pair province matrix, B11 sample honesty)', ['scripts/test_v126_single_sources_of_truth.py']),
         ('v127 Turn 3 final convergence (B1/B3 deterministic data_manifest, B2 config/contract, B7 single mount, B12 tokens)', ['scripts/test_v127_final_b1_b2_b3_b7_b12.py']),
         ('v128 E5 local diagnostics & zero-PII copyable support report', ['scripts/test_v128_local_diagnostics.py']),
         ('v131 clean learner headings (no v103/v104 tags) & Plan-tab single home for Toolkit', ['scripts/test_v131_clean_headings_and_single_home.py']),
         ('v132 disambiguated Plan progress label & estimator official-source attribution', ['scripts/test_v132_plan_label_and_estimator_source.py']),
         ('v135 CI pipeline convergence (catalogue_data.js + data_manifest.json rebuild & commit)', ['scripts/test_v135_pipeline_convergence.py']),
         ('v136 SA prospectus discovery (Guide for Applicants/Yearbook/Handbook, priority crawl, BOM-safe PDF)', ['scripts/test_v136_prospectus_discovery.py']),
         ('v139 AI reader resilience (Gemini 2.5 Flash + 404 fallback, fast-fail auth, Tech Maths/CAT/EGD)', ['scripts/test_v139_ai_reader_and_subjects.py']),
         ('v140 AI key preflight, Anthropic fallback, brand assets & polish layer', ['scripts/test_v140_ai_key_preflight.py']),
         ('v140b publish-gate allowlist, workflow hygiene, restore drill, release helpers, CI files', ['scripts/test_v140b_gates_ci_backups.py']),
         ('v141 1200x630 WhatsApp/OpenGraph share card, self-hosted Inter fonts & freshness dashboard', ['scripts/test_v141_share_card.py']),
         ('v142 AI extraction agreement stats (Roadmap #6) & offline Subject Boost Simulator', ['scripts/test_v142_extraction_stats_and_whatif.py']),
         ('v143 real-browser 360px visual CI (Roadmap #4) & offline Subject-Choice Impact Guard', ['scripts/test_v143_subject_guard_and_visual_ci.py']),
         ('v144 offline Funding & Bursary Route Matcher (bursary_match.js)', ['scripts/test_v144_bursary_matcher.py']),
         ('v147 official 2027 sources, verified SA ATS boards & 3 UX/a11y fixes', ['scripts/test_v147_round_improvements.py']),
         ('v148 TVET national programme linkage, UKZN/NWU/TUT 2027 PDFs & provincial ATS keywords', ['scripts/test_v148_tvet_linkage_and_sources.py']),
         ('v149 UFS/DUT/UWC 2027 PDFs, foreign-remote job filter, study-search a11y & TVET freshness', ['scripts/test_v149_sources_jobs_and_fixes.py']),
         ('v150 10 confirmed 2027 PDFs, IT/Entry-Level job badges & 5 TalkBack aria-labels', ['scripts/test_v150_milestone_sources_and_a11y.py']),
         ('v151 VUT 2027 PDF (11 confirmed), UMP closing date, IT/Entry-Level job filter & qual-level a11y', ['scripts/test_v151_vut_ump_and_it_filter.py']),
         ('v152 SMU closing date, dark-mode indigo badge contrast & Work filter aria-pressed states', ['scripts/test_v152_dark_badges_and_work_a11y.py']),
         ('v153 UNISA 2027 PDF, Wits/SU dates, Entersekt ATS & WCAG a11y fixes', ['scripts/test_v153_sources_ats_and_a11y.py']),
         ('v154 multi-key Gemini rotation pool (GEMINI_API_KEY + _1.._4)', ['scripts/test_v154_gemini_key_rotation.py']),
         ('v155 Gemini 2026 model fallback, data-refresh pip deps & Termux SAST fallback', ['scripts/test_v155_live_ci_and_gemini_models.py']),
         ('v156 pipeline test isolation, fonttools & inline SA table-row extraction', ['scripts/test_v156_pipeline_isolation_and_table_rows.py']),
         ('v157 pipeline_state.json reset & docs/rows defense-in-depth', ['scripts/test_v157_pipeline_state_reset.py']),
         ('v158 automation test isolation from live extracted rows', ['scripts/test_v158_automation_live_data_isolation.py']),
         ('v161a honest counts, example marks, deadline badges, PDF import & real tab visual smoke', ['scripts/test_v161a_honest_counts_and_real_phone_fixes.py']),
         ('v161b adaptive My next steps journey & plain-language copy', ['scripts/test_v161b_journey_and_plain_language.py']),
         ('v161c learner feedback loop, journey snooze, TLS intermediate repair, bot-check & hand-downloaded PDFs', ['scripts/test_v161c_learning_loop_and_fetch_repairs.py']),
         ('v162 careers open, real SA job search, Adzuna jobs, tidy Settings, scan never hangs', ['scripts/test_v162_careers_jobs_settings_scan.py']),
         ('v163 logo A (Sunrise path), cache-busted icons & live-site share card', ['scripts/test_v163_logo_a_and_share.py']),
         ('v164 workflows install PDF/OCR tools & tolerant AI JSON parser', ['scripts/test_v164_ci_tools_and_ai_json.py']),
         ('v165 clean run summary (no fake test publishes) & dead job board removed', ['scripts/test_v165_clean_summary_and_dead_board.py']),
         ('v166 job search always visible & qualification answers on the spot', ['scripts/test_v166_jobs_visible_and_qualify_answers.py']),
         ('v167 Home redesign with live tiles', ['scripts/test_v167_home_redesign.py']),
         ('v168 Your marks rows', ['scripts/test_v168_marks_rows.py'])]


def main():
    bad = 0
    for name, cmd in STEPS:
        r = subprocess.run([sys.executable] + cmd, cwd=ROOT, capture_output=True, text=True)
        print('%-4s %s' % ('PASS' if r.returncode == 0 else 'FAIL', name))
        if r.returncode:
            bad += 1; print((r.stdout + r.stderr)[-1500:])
    if shutil.which('node'):
        r = subprocess.run(['node', 'tests/run.mjs'], cwd=ROOT, capture_output=True, text=True)
        print('%-4s %s' % ('PASS' if r.returncode == 0 else 'FAIL', 'site tests (' + (r.stdout.strip().split('\n') or [''])[-1].strip() + ')'))
        bad += bool(r.returncode)
        r2 = subprocess.run(['node', '--test', 'tests/test_v93_evolved.mjs'], cwd=ROOT, capture_output=True, text=True)
        print('%-4s %s' % ('PASS' if r2.returncode == 0 else 'FAIL', 'v93 evolved JS engines (NCV L4, Reverse-APS, BM25, Trusted Types)'))
        bad += bool(r2.returncode)
        r3 = subprocess.run(['node', '--test', 'tests/test_core_logic_edge_cases.mjs'], cwd=ROOT, capture_output=True, text=True)
        print('%-4s %s' % ('PASS' if r3.returncode == 0 else 'FAIL', 'core logic edge cases (APS, Maths Lit vs Maths, UMP LO/2, NCV/TVET)'))
        bad += bool(r3.returncode)
        r4 = subprocess.run(['node', '--test', 'tests/test_eligibility_characterization_50plus.mjs'], cwd=ROOT, capture_output=True, text=True)
        print('%-4s %s' % ('PASS' if r4.returncode == 0 else 'FAIL', 'E2 eligibility characterization suite (55 mark sets)'))
        bad += bool(r4.returncode)
        r5 = subprocess.run(['node', '--test', 'tests/test_render_all_tabs.mjs'], cwd=ROOT, capture_output=True, text=True)
        print('%-4s %s' % ('PASS' if r5.returncode == 0 else 'FAIL', 'v133 full 5-tab runtime DOM render guard (zero ReferenceError/fallback)'))
        if r5.returncode:
            print((r5.stdout + r5.stderr)[-1500:])
        bad += bool(r5.returncode)
    else:
        print('SKIP site tests (node is not installed)')
    total_gates = len(STEPS) + (5 if shutil.which('node') else 0)
    print('\nALL CHECKS PASSED (%d/%d gates passed)' % (total_gates - bad, total_gates) if not bad else '\n%d STEP(S) FAILED' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
