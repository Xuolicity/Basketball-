ADMIN_HTML = """
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>HoopLens 管理工作台</title>
    <style>
      :root {
        --bg: #070b12;
        --surface: #0d1420;
        --surface-2: #111b2a;
        --surface-3: #172337;
        --line: rgba(148, 163, 184, 0.18);
        --text: #eef4ff;
        --muted: #8ea0b8;
        --soft: #c8d4e4;
        --accent: #4f8cff;
        --accent-2: #20c997;
        --danger: #ff6b6b;
        --warn: #ffd166;
        --shadow: 0 18px 50px rgba(0, 0, 0, 0.35);
      }
      body.light {
        --bg: #f4f7fb;
        --surface: #ffffff;
        --surface-2: #f8fafc;
        --surface-3: #eef3f9;
        --line: rgba(15, 23, 42, 0.12);
        --text: #0f172a;
        --muted: #64748b;
        --soft: #334155;
        --shadow: 0 18px 45px rgba(15, 23, 42, 0.12);
      }
      * { box-sizing: border-box; }
      body {
        margin: 0;
        background: var(--bg);
        color: var(--text);
        font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 14px;
      }
      button, input, select, textarea { font: inherit; }
      button {
        height: 36px;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--surface-2);
        color: var(--text);
        padding: 0 12px;
        cursor: pointer;
      }
      button:hover { border-color: rgba(79, 140, 255, 0.65); }
      button.primary {
        border-color: rgba(79, 140, 255, 0.8);
        background: linear-gradient(135deg, var(--accent), #6ba5ff);
        color: #fff;
      }
      button.ghost { background: transparent; }
      input, select, textarea {
        width: 100%;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--surface-2);
        color: var(--text);
        outline: none;
      }
      input, select { height: 38px; padding: 0 11px; }
      textarea { min-height: 96px; padding: 10px 11px; resize: vertical; }
      label {
        display: block;
        margin: 0 0 7px;
        color: var(--muted);
        font-size: 12px;
      }
      table { width: 100%; border-collapse: collapse; table-layout: fixed; }
      th, td {
        padding: 12px 14px;
        border-bottom: 1px solid var(--line);
        text-align: left;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      th {
        color: var(--muted);
        font-weight: 650;
        background: color-mix(in srgb, var(--surface-2) 84%, transparent);
      }
      tr:hover td { background: color-mix(in srgb, var(--surface-3) 58%, transparent); }
      .app {
        display: grid;
        grid-template-columns: 256px 1fr;
        min-height: 100vh;
      }
      .sidebar {
        position: sticky;
        top: 0;
        height: 100vh;
        padding: 18px 14px;
        border-right: 1px solid var(--line);
        background: linear-gradient(180deg, color-mix(in srgb, var(--surface) 96%, #162544), var(--surface));
      }
      .brand {
        display: flex;
        gap: 12px;
        align-items: center;
        padding: 4px 8px 18px;
      }
      .logo {
        width: 38px;
        height: 38px;
        border-radius: 10px;
        display: grid;
        place-items: center;
        background: linear-gradient(135deg, #4f8cff, #20c997);
        color: #fff;
        font-weight: 800;
        letter-spacing: 0;
      }
      .brand-title { font-size: 17px; font-weight: 760; }
      .brand-subtitle { color: var(--muted); font-size: 12px; margin-top: 2px; }
      .nav { display: grid; gap: 6px; margin-top: 8px; }
      .nav button {
        justify-content: flex-start;
        display: flex;
        align-items: center;
        gap: 10px;
        height: 42px;
        border: 0;
        background: transparent;
        color: var(--muted);
      }
      .nav button.active {
        background: color-mix(in srgb, var(--accent) 18%, transparent);
        color: var(--text);
      }
      .nav-icon {
        width: 22px;
        text-align: center;
        color: inherit;
      }
      .shell { min-width: 0; }
      .topbar {
        position: sticky;
        top: 0;
        z-index: 4;
        height: 64px;
        display: grid;
        grid-template-columns: minmax(260px, 520px) auto;
        align-items: center;
        gap: 18px;
        padding: 0 24px;
        border-bottom: 1px solid var(--line);
        backdrop-filter: blur(18px);
        background: color-mix(in srgb, var(--bg) 86%, transparent);
      }
      .global-search { position: relative; }
      .global-search input { padding-left: 36px; }
      .global-search span {
        position: absolute;
        left: 12px;
        top: 9px;
        color: var(--muted);
      }
      .top-actions {
        display: flex;
        justify-content: flex-end;
        align-items: center;
        gap: 10px;
      }
      .user-chip {
        height: 36px;
        display: flex;
        gap: 9px;
        align-items: center;
        padding: 0 12px;
        border: 1px solid var(--line);
        border-radius: 999px;
        color: var(--soft);
        background: var(--surface-2);
      }
      .avatar {
        width: 22px;
        height: 22px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        background: var(--accent);
        color: #fff;
        font-size: 12px;
        font-weight: 700;
      }
      .content { padding: 24px; }
      .page-head {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 16px;
        margin-bottom: 18px;
      }
      .eyebrow { color: var(--accent-2); font-size: 12px; font-weight: 700; text-transform: uppercase; }
      h1 { margin: 5px 0 0; font-size: 26px; letter-spacing: 0; }
      .page-desc { margin: 6px 0 0; color: var(--muted); line-height: 1.6; }
      .grid { display: grid; gap: 16px; }
      .cards { grid-template-columns: repeat(4, minmax(0, 1fr)); }
      .two-col { grid-template-columns: minmax(0, 1.35fr) minmax(320px, 0.65fr); }
      .card {
        border: 1px solid var(--line);
        border-radius: 12px;
        background: linear-gradient(180deg, color-mix(in srgb, var(--surface) 96%, #233a5c), var(--surface));
        box-shadow: var(--shadow);
      }
      .card.pad { padding: 18px; }
      .metric-title { color: var(--muted); font-size: 13px; }
      .metric-value { margin-top: 9px; font-size: 28px; font-weight: 780; }
      .metric-foot { margin-top: 8px; color: var(--muted); font-size: 12px; }
      .panel-head {
        min-height: 56px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 14px 16px;
        border-bottom: 1px solid var(--line);
      }
      .panel-title { font-weight: 740; }
      .panel-subtitle { margin-top: 3px; color: var(--muted); font-size: 12px; }
      .toolbar {
        display: grid;
        grid-template-columns: minmax(180px, 320px) 150px 150px 150px auto;
        gap: 12px;
        padding: 14px 16px;
        border-bottom: 1px solid var(--line);
      }
      .teams-toolbar {
        display: grid;
        grid-template-columns: minmax(240px, 1.2fr) 170px 170px 170px 170px auto auto;
        gap: 14px;
        align-items: end;
        margin-bottom: 22px;
      }
      .search-field { position: relative; }
      .search-field input { padding-left: 38px; }
      .search-field span {
        position: absolute;
        left: 13px;
        top: 38px;
        color: var(--muted);
      }
      .team-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(280px, 1fr));
        gap: 18px;
      }
      .team-card {
        min-height: 270px;
        position: relative;
        display: grid;
        grid-template-rows: auto 1fr auto;
        padding: 16px;
        border: 1px solid var(--line);
        border-radius: 10px;
        background:
          radial-gradient(circle at 20% 0%, rgba(79, 140, 255, 0.16), transparent 36%),
          linear-gradient(180deg, color-mix(in srgb, var(--surface-2) 92%, #1f2f48), var(--surface));
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.22);
      }
      .team-card:hover {
        border-color: rgba(79, 140, 255, 0.45);
        transform: translateY(-1px);
      }
      .team-star {
        position: absolute;
        top: 14px;
        right: 14px;
        width: 30px;
        height: 30px;
        padding: 0;
        border: 0;
        background: transparent;
        color: #f8c14a;
        font-size: 22px;
      }
      .team-card-head {
        display: grid;
        grid-template-columns: 72px 1fr;
        gap: 14px;
        align-items: center;
        padding-right: 26px;
      }
      .team-logo {
        width: 70px;
        height: 70px;
        object-fit: contain;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.04);
      }
      .team-logo-fallback {
        width: 70px;
        height: 70px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        background: linear-gradient(135deg, var(--accent), #2ad0a4);
        color: #fff;
        font-size: 20px;
        font-weight: 780;
      }
      .team-name { font-size: 16px; font-weight: 760; line-height: 1.35; }
      .team-name button,
      .player-link,
      .crumb-link {
        border: 0;
        background: transparent;
        color: inherit;
        padding: 0;
        height: auto;
        text-align: left;
      }
      .team-name button:hover,
      .player-link:hover,
      .crumb-link:hover {
        color: var(--accent);
        text-decoration: underline;
      }
      .team-name .abbr { color: #79a7ff; margin-left: 4px; }
      .team-en { margin-top: 7px; color: var(--muted); }
      .team-meta {
        display: grid;
        gap: 8px;
        align-content: start;
        margin: 18px 0;
        color: var(--soft);
      }
      .team-meta-row {
        display: grid;
        grid-template-columns: 70px 1fr;
        gap: 8px;
      }
      .team-meta-label { color: var(--muted); }
      .team-card-foot {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }
      .team-actions { display: flex; gap: 8px; align-items: center; }
      .icon-button {
        width: 32px;
        height: 32px;
        padding: 0;
        display: grid;
        place-items: center;
        color: var(--muted);
        background: transparent;
      }
      .team-pagination {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        margin-top: 24px;
        color: var(--muted);
      }
      .page-button {
        min-width: 34px;
        width: 34px;
        padding: 0;
      }
      .page-button.active {
        border-color: var(--accent);
        color: var(--text);
        background: color-mix(in srgb, var(--accent) 24%, transparent);
      }
      .empty-state {
        min-height: 220px;
        display: grid;
        place-items: center;
        color: var(--muted);
        border: 1px dashed var(--line);
        border-radius: 12px;
      }
      .team-detail-hero {
        display: grid;
        grid-template-columns: minmax(420px, 0.95fr) minmax(360px, 1.05fr);
        gap: 16px;
        margin-bottom: 16px;
      }
      .team-identity {
        position: relative;
        min-height: 250px;
        overflow: hidden;
        padding: 22px;
      }
      .team-identity::before {
        content: "";
        position: absolute;
        inset: 0;
        background:
          radial-gradient(circle at 18% 18%, rgba(79, 140, 255, 0.22), transparent 34%),
          radial-gradient(circle at 82% 0%, rgba(32, 201, 151, 0.16), transparent 28%);
        pointer-events: none;
      }
      .team-identity-inner {
        position: relative;
        display: grid;
        grid-template-columns: 128px 1fr;
        gap: 20px;
        align-items: start;
      }
      .team-detail-logo {
        width: 122px;
        height: 122px;
        object-fit: contain;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid var(--line);
      }
      .team-detail-title {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
      }
      .team-detail-title h2 {
        margin: 0;
        font-size: 26px;
      }
      .team-detail-title .abbr {
        color: var(--accent-2);
        font-size: 20px;
        font-weight: 760;
      }
      .team-facts {
        display: grid;
        grid-template-columns: repeat(5, minmax(70px, 1fr));
        gap: 12px;
        margin-top: 24px;
      }
      .team-fact {
        padding-right: 12px;
        border-right: 1px solid var(--line);
      }
      .team-fact:last-child { border-right: 0; }
      .team-fact-value { font-weight: 760; color: var(--text); }
      .team-fact-label { margin-top: 6px; color: var(--muted); font-size: 12px; }
      .team-intro-card {
        min-height: 250px;
        display: grid;
        grid-template-rows: auto 1fr;
        overflow: hidden;
      }
      .team-intro-body {
        display: grid;
        grid-template-columns: 1fr 230px;
        gap: 16px;
        padding: 16px;
      }
      .team-arena-art {
        min-height: 130px;
        border-radius: 10px;
        border: 1px solid var(--line);
        background:
          radial-gradient(circle at 52% 30%, rgba(32, 201, 151, 0.28), transparent 22%),
          linear-gradient(135deg, rgba(79, 140, 255, 0.22), rgba(32, 201, 151, 0.1)),
          repeating-linear-gradient(90deg, transparent 0 24px, rgba(255, 255, 255, 0.04) 24px 25px);
      }
      .team-detail-strip {
        display: grid;
        grid-template-columns: repeat(8, minmax(0, 1fr));
        margin-bottom: 18px;
      }
      .team-section-grid {
        display: grid;
        grid-template-columns: minmax(520px, 1.1fr) minmax(380px, 0.9fr);
        gap: 16px;
      }
      .team-roster-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
        padding: 16px;
      }
      .roster-card {
        display: grid;
        grid-template-columns: 52px 1fr auto;
        align-items: center;
        gap: 12px;
        min-height: 74px;
        padding: 10px;
        border: 1px solid var(--line);
        border-radius: 10px;
        background: color-mix(in srgb, var(--surface-2) 72%, transparent);
      }
      .roster-card:hover { border-color: rgba(79, 140, 255, 0.45); }
      .roster-meta {
        color: var(--muted);
        font-size: 12px;
        margin-top: 4px;
      }
      .team-placeholder-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
        margin-top: 16px;
      }
      .player-table th,
      .player-table td { font-size: 13px; }
      .player-table {
        min-width: 1280px;
        table-layout: auto;
      }
      .player-table th {
        overflow: visible;
        text-overflow: clip;
      }
      .player-cell {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
      }
      .headshot {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        object-fit: cover;
        background: var(--surface-3);
        border: 1px solid var(--line);
      }
      .team-mini {
        width: 26px;
        height: 26px;
        object-fit: contain;
        vertical-align: middle;
        margin-right: 8px;
      }
      .ops {
        display: flex;
        gap: 8px;
        justify-content: flex-end;
      }
      .detail-top {
        display: grid;
        grid-template-columns: minmax(360px, 0.95fr) minmax(420px, 1.35fr) minmax(300px, 0.8fr);
        gap: 16px;
      }
      .profile-hero {
        position: relative;
        min-height: 260px;
        overflow: hidden;
      }
      .profile-bg {
        position: absolute;
        inset: 0;
        opacity: 0.18;
        background: radial-gradient(circle at 30% 20%, var(--accent), transparent 45%);
      }
      .profile-body {
        position: relative;
        display: grid;
        grid-template-columns: 150px 1fr;
        gap: 16px;
        height: 100%;
        padding: 18px;
      }
      .profile-photo {
        align-self: end;
        width: 150px;
        height: 210px;
        object-fit: contain;
      }
      .profile-info h2 { margin: 0 0 6px; font-size: 22px; }
      .profile-info .team-line { color: var(--soft); margin-bottom: 14px; }
      .bio-grid {
        display: grid;
        grid-template-columns: 82px 1fr;
        gap: 8px 12px;
        color: var(--soft);
        font-size: 13px;
      }
      .bio-label { color: var(--muted); }
      .stat-strip {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 0;
        padding: 20px 16px 10px;
      }
      .stat-box {
        min-height: 64px;
        display: grid;
        place-items: center;
        border-right: 1px solid var(--line);
      }
      .stat-box:last-child { border-right: 0; }
      .stat-value { font-size: 23px; font-weight: 780; }
      .stat-label { color: var(--muted); font-size: 12px; margin-top: 4px; }
      .detail-substats {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        padding: 16px;
        border-top: 1px solid var(--line);
        color: var(--soft);
        text-align: center;
      }
      .radar-placeholder {
        min-height: 220px;
        display: grid;
        place-items: center;
        padding: 20px;
      }
      .radar-shape {
        width: 150px;
        height: 150px;
        clip-path: polygon(50% 0%, 92% 27%, 80% 84%, 20% 84%, 8% 27%);
        background: linear-gradient(135deg, rgba(126, 87, 255, 0.7), rgba(126, 87, 255, 0.28));
        border: 1px solid rgba(166, 130, 255, 0.7);
      }
      .detail-tabs {
        display: flex;
        gap: 28px;
        margin: 16px 0 12px;
        color: var(--muted);
      }
      .detail-tabs span.active {
        color: #8b5cf6;
        border-bottom: 2px solid #8b5cf6;
        padding-bottom: 8px;
      }
      .crumb-link {
        color: var(--accent);
        margin-right: 6px;
      }
      .detail-bottom {
        display: grid;
        grid-template-columns: minmax(360px, 1fr) minmax(420px, 1.2fr) minmax(260px, 0.75fr);
        gap: 16px;
      }
      .trend-placeholder {
        min-height: 220px;
        padding: 18px;
        color: var(--muted);
        background:
          linear-gradient(var(--line) 1px, transparent 1px),
          linear-gradient(90deg, var(--line) 1px, transparent 1px);
        background-size: 42px 42px;
        display: grid;
        place-items: center;
      }
      .award-list { display: grid; gap: 13px; padding: 16px; }
      .award-item { display: grid; grid-template-columns: 28px 1fr; gap: 10px; align-items: start; color: var(--soft); }
      .award-icon { color: var(--warn); font-size: 20px; }
      .table-wrap { overflow: auto; }
      .career-card { margin-bottom: 16px; }
      .career-table {
        min-width: 920px;
        table-layout: auto;
      }
      .career-table th,
      .career-table td {
        padding: 10px 12px;
        white-space: nowrap;
        overflow: visible;
        text-overflow: clip;
        font-size: 13px;
      }
      .career-table th { font-size: 12px; }
      .career-table th:not(:first-child),
      .career-table td:not(:first-child) {
        text-align: right;
      }
      .career-table th:first-child,
      .career-table td:first-child,
      .career-table th:nth-child(2),
      .career-table td:nth-child(2) {
        text-align: left;
      }
      .career-table tbody tr:nth-child(even) td {
        background: color-mix(in srgb, var(--surface-2) 35%, transparent);
      }
      .badge {
        display: inline-flex;
        align-items: center;
        height: 24px;
        padding: 0 8px;
        border-radius: 999px;
        background: color-mix(in srgb, var(--accent-2) 18%, transparent);
        color: var(--accent-2);
        font-size: 12px;
        font-weight: 700;
      }
      .badge.muted {
        background: color-mix(in srgb, var(--muted) 18%, transparent);
        color: var(--muted);
      }
      .status { min-height: 20px; color: var(--muted); font-size: 12px; }
      .status.error { color: var(--danger); }
      .segmented {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px;
        border: 1px solid var(--line);
        border-radius: 10px;
        background: var(--surface-2);
      }
      .segmented button {
        height: 30px;
        border: 0;
        background: transparent;
        color: var(--muted);
      }
      .segmented button.active {
        color: var(--text);
        background: color-mix(in srgb, var(--accent) 24%, transparent);
      }
      .metric-tip {
        display: inline-flex;
        position: relative;
        white-space: nowrap;
        text-decoration: underline dotted color-mix(in srgb, var(--muted) 70%, transparent);
        text-underline-offset: 3px;
        cursor: help;
      }
      .metric-tooltip {
        position: fixed;
        z-index: 100;
        max-width: 280px;
        padding: 10px 12px;
        border: 1px solid color-mix(in srgb, var(--accent) 45%, var(--line));
        border-radius: 8px;
        background: color-mix(in srgb, var(--surface-2) 94%, #0b1220);
        color: var(--text);
        box-shadow: var(--shadow);
        font-size: 12px;
        line-height: 1.55;
        pointer-events: none;
      }
      .quick-list { display: grid; gap: 10px; }
      .quick-list button {
        height: 44px;
        text-align: left;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      .query-layout {
        display: grid;
        grid-template-columns: minmax(0, 1fr) 320px;
        gap: 16px;
        min-height: calc(100vh - 136px);
      }
      .query-main {
        min-height: 640px;
        display: grid;
        grid-template-rows: 1fr auto;
        overflow: hidden;
      }
      .query-thread {
        overflow: auto;
        padding: 20px;
      }
      .query-welcome {
        max-width: 760px;
        margin: 52px auto;
        text-align: center;
      }
      .query-welcome h2 { margin: 0; font-size: 28px; }
      .query-welcome p { color: var(--muted); line-height: 1.7; }
      .question-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
        margin-top: 24px;
      }
      .question-card {
        min-height: 78px;
        text-align: left;
        padding: 14px;
        border-radius: 10px;
        background: color-mix(in srgb, var(--surface-2) 82%, transparent);
      }
      .message-row {
        display: grid;
        grid-template-columns: 34px minmax(0, 1fr);
        gap: 12px;
        margin-bottom: 18px;
      }
      .message-row.user {
        grid-template-columns: minmax(0, 1fr) 34px;
      }
      .message-avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        background: linear-gradient(135deg, var(--accent), #7c3aed);
        color: #fff;
        font-weight: 760;
      }
      .message-bubble {
        max-width: 920px;
        border: 1px solid var(--line);
        border-radius: 12px;
        padding: 14px;
        background: color-mix(in srgb, var(--surface-2) 84%, transparent);
        color: var(--soft);
        line-height: 1.65;
      }
      .message-row.user .message-bubble {
        justify-self: end;
        background: linear-gradient(135deg, rgba(79, 140, 255, 0.42), rgba(124, 58, 237, 0.42));
        color: var(--text);
      }
      .query-result-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 10px;
      }
      .query-result-actions {
        display: flex;
        justify-content: flex-end;
        gap: 8px;
        margin-top: 12px;
      }
      .sql-panel {
        margin-top: 12px;
        padding: 12px;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: rgba(0, 0, 0, 0.16);
        color: var(--soft);
        white-space: pre-wrap;
        overflow: auto;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 12px;
      }
      .query-chart {
        margin-top: 12px;
        padding: 14px;
        border: 1px solid var(--line);
        border-radius: 10px;
        background: color-mix(in srgb, var(--surface) 68%, transparent);
      }
      .query-chart-row {
        display: grid;
        grid-template-columns: minmax(120px, 190px) 1fr 58px;
        gap: 10px;
        align-items: center;
        margin: 9px 0;
      }
      .query-chart-bar {
        height: 12px;
        border-radius: 999px;
        background: linear-gradient(90deg, var(--accent), #7c3aed);
      }
      .query-composer {
        padding: 14px;
        border-top: 1px solid var(--line);
      }
      .composer-box {
        display: grid;
        grid-template-columns: 1fr 52px;
        gap: 10px;
        align-items: end;
        border: 1px solid color-mix(in srgb, var(--accent) 48%, var(--line));
        border-radius: 12px;
        padding: 10px;
        background: var(--surface-2);
      }
      .composer-box textarea {
        min-height: 58px;
        max-height: 150px;
        border: 0;
        background: transparent;
        resize: none;
      }
      .composer-box button {
        height: 52px;
        width: 52px;
        padding: 0;
        border-radius: 10px;
        font-size: 20px;
      }
      .query-side {
        display: grid;
        grid-template-rows: auto auto 1fr;
        gap: 16px;
      }
      .history-list, .suggestion-list {
        display: grid;
        gap: 10px;
        padding: 14px;
      }
      .history-list button, .suggestion-list button {
        height: auto;
        min-height: 44px;
        text-align: left;
        justify-content: flex-start;
      }
      .model-config {
        display: grid;
        gap: 10px;
        padding: 14px;
      }
      .model-config label {
        display: grid;
        gap: 6px;
        color: var(--muted);
        font-size: 12px;
      }
      .model-config input {
        height: 38px;
      }
      .model-config .switch-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        color: var(--soft);
      }
      .model-config .switch-row input {
        width: auto;
        height: auto;
      }
      .model-status {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }
      .sync-task-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(260px, 1fr));
        gap: 14px;
        padding: 16px;
      }
      .sync-task-card {
        min-height: 210px;
        display: grid;
        grid-template-rows: auto 1fr auto;
        gap: 12px;
        padding: 15px;
        border: 1px solid var(--line);
        border-radius: 10px;
        background: linear-gradient(180deg, color-mix(in srgb, var(--surface-2) 92%, #203552), var(--surface));
      }
      .sync-task-card.disabled {
        opacity: 0.72;
      }
      .sync-task-head {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 12px;
      }
      .sync-task-title {
        font-size: 15px;
        font-weight: 760;
      }
      .sync-task-desc {
        margin-top: 8px;
        color: var(--soft);
        line-height: 1.55;
        font-size: 13px;
      }
      .sync-task-meta {
        display: grid;
        gap: 6px;
        color: var(--muted);
        font-size: 12px;
      }
      .sync-task-foot {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }
      .sync-task-foot button[disabled] {
        cursor: not-allowed;
        opacity: 0.58;
      }
      .import-status {
        min-height: 20px;
        padding: 0 16px 14px;
        color: var(--muted);
        font-size: 12px;
      }
      .placeholder-chart {
        min-height: 260px;
        display: grid;
        place-items: center;
        color: var(--muted);
        background:
          linear-gradient(var(--line) 1px, transparent 1px),
          linear-gradient(90deg, var(--line) 1px, transparent 1px);
        background-size: 40px 40px;
        border-radius: 0 0 12px 12px;
      }
      .bars { display: grid; gap: 10px; padding: 16px; }
      .bar-row { display: grid; grid-template-columns: 160px 1fr 42px; gap: 10px; align-items: center; }
      .bar-track { height: 10px; border-radius: 999px; background: var(--surface-3); overflow: hidden; }
      .bar-fill { height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
      .drawer {
        position: fixed;
        top: 0;
        right: 0;
        z-index: 20;
        width: min(680px, 100vw);
        height: 100vh;
        display: grid;
        grid-template-rows: 68px 1fr 64px;
        background: var(--surface);
        border-left: 1px solid var(--line);
        box-shadow: var(--shadow);
        transform: translateX(100%);
        transition: transform 180ms ease;
      }
      .drawer.open { transform: translateX(0); }
      .drawer-head, .drawer-foot {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 0 20px;
        border-bottom: 1px solid var(--line);
      }
      .drawer-foot { border-top: 1px solid var(--line); border-bottom: 0; justify-content: flex-end; }
      .drawer form {
        overflow: auto;
        padding: 18px 20px;
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 14px;
      }
      .wide { grid-column: 1 / -1; }
      .translation-note { margin-top: 6px; color: var(--accent-2); font-size: 12px; }
      .section { display: none; }
      .section.active { display: block; }
      @media (max-width: 1100px) {
        .app { grid-template-columns: 86px 1fr; }
        .brand-copy, .nav-label { display: none; }
        .cards, .two-col { grid-template-columns: 1fr; }
        .teams-toolbar { grid-template-columns: 1fr 1fr; }
        .sync-task-grid { grid-template-columns: repeat(2, minmax(240px, 1fr)); }
        .query-layout { grid-template-columns: 1fr; }
        .team-detail-hero, .team-section-grid, .team-placeholder-grid { grid-template-columns: 1fr; }
        .team-detail-strip { grid-template-columns: repeat(4, minmax(0, 1fr)); }
      }
      @media (max-width: 900px) {
        .team-grid { grid-template-columns: repeat(2, minmax(220px, 1fr)); }
        .team-roster-grid { grid-template-columns: 1fr; }
      }
      @media (max-width: 760px) {
        .app { grid-template-columns: 1fr; }
        .sidebar { position: static; height: auto; }
        .nav { grid-template-columns: repeat(5, 1fr); }
        .topbar { grid-template-columns: 1fr; height: auto; padding: 14px; }
        .toolbar, .teams-toolbar, .team-grid, .sync-task-grid, .team-identity-inner, .team-intro-body, .question-grid { grid-template-columns: 1fr; }
        .team-facts, .team-detail-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .drawer form { grid-template-columns: 1fr; }
      }
    </style>
  </head>
  <body>
    <div class="app">
      <aside class="sidebar">
        <div class="brand">
          <div class="logo">HL</div>
          <div class="brand-copy">
            <div class="brand-title">HoopLens</div>
            <div class="brand-subtitle">Basketball Intelligence</div>
          </div>
        </div>
        <nav class="nav">
          <button class="active" data-section="dashboard"><span class="nav-icon">◆</span><span class="nav-label">仪表盘</span></button>
          <button data-section="query"><span class="nav-icon">⌕</span><span class="nav-label">自然语言查询</span></button>
          <button data-section="teams"><span class="nav-icon">◈</span><span class="nav-label">球队管理</span></button>
          <button data-section="players"><span class="nav-icon">●</span><span class="nav-label">球员管理</span></button>
          <button data-section="imports"><span class="nav-icon">▲</span><span class="nav-label">数据导入</span></button>
        </nav>
      </aside>

      <div class="shell">
        <header class="topbar">
          <div class="global-search">
            <span>⌕</span>
            <input id="globalSearch" placeholder="搜索球员、球队或别名" />
          </div>
          <div class="top-actions">
            <button id="languageToggleBtn">原始视图</button>
            <button id="themeToggleBtn">浅色主题</button>
            <div class="user-chip"><span class="avatar">D</span><span>个人模式</span></div>
          </div>
        </header>

        <main class="content">
          <section id="dashboard" class="section active">
            <div class="page-head">
              <div>
                <div class="eyebrow">Overview</div>
                <h1>数据底座仪表盘</h1>
                <p class="page-desc">当前先聚焦球队、球员、别名和同步记录，后续比赛与赛季数据会接入同一套工作台。</p>
              </div>
            </div>
            <div class="grid cards" id="metricCards"></div>
            <div class="grid two-col" style="margin-top: 16px;">
              <div class="card">
                <div class="panel-head">
                  <div>
                    <div class="panel-title">数据覆盖概览</div>
                    <div class="panel-subtitle">基于当前主数据库字段完整度</div>
                  </div>
                </div>
                <div class="bars" id="coverageBars"></div>
              </div>
              <div class="card">
                <div class="panel-head">
                  <div>
                    <div class="panel-title">快捷入口</div>
                    <div class="panel-subtitle">高频数据维护动作</div>
                  </div>
                </div>
                <div class="quick-list" style="padding: 16px;">
                  <button data-section-jump="players">查看球员主数据 <span>→</span></button>
                  <button data-section-jump="teams">维护球队信息 <span>→</span></button>
                  <button data-section-jump="imports">查看同步记录 <span>→</span></button>
                </div>
              </div>
            </div>
            <div class="card" style="margin-top: 16px;">
              <div class="panel-head">
                <div>
                  <div class="panel-title">最近同步记录</div>
                  <div class="panel-subtitle">采集任务执行状态</div>
                </div>
              </div>
              <div class="table-wrap"><table id="dashboardSyncTable"></table></div>
            </div>
          </section>

          <section id="query" class="section">
            <div class="page-head">
              <div>
                <div class="eyebrow">Ask Data</div>
                <h1>自然语言查询</h1>
                <p class="page-desc">用自然语言提问 NBA 数据。当前优先使用本地规则，复杂问题会进入可配置的云端 Text-to-SQL 兜底。</p>
              </div>
              <div class="status" id="queryStatus"></div>
            </div>
            <div class="query-layout">
              <div class="card query-main">
                <div id="queryThread" class="query-thread"></div>
                <div class="query-composer">
                  <div class="composer-box">
                    <textarea id="queryInput" placeholder="请输入你的问题，例如：本赛季得分前10的球员是谁？"></textarea>
                    <button class="primary" id="sendQueryBtn" title="发送">➤</button>
                  </div>
                  <div class="panel-subtitle" style="margin-top: 8px;">简单问题走本地规则，未命中的复杂问题会尝试调用 Text-to-SQL 模型。</div>
                </div>
              </div>
              <aside class="query-side">
                <div class="card">
                  <div class="panel-head"><div><div class="panel-title">历史对话</div><div class="panel-subtitle">当前浏览器会话</div></div><button id="newQueryBtn">新建对话</button></div>
                  <div id="queryHistory" class="history-list"></div>
                </div>
                <div class="card">
                  <div class="panel-head"><div><div class="panel-title">推荐问题</div><div class="panel-subtitle">点击即可提问</div></div></div>
                  <div id="querySuggestions" class="suggestion-list"></div>
                </div>
                <div class="card">
                  <div class="panel-head"><div><div class="panel-title">模型配置</div><div class="panel-subtitle">本地规则未命中时启用</div></div></div>
                  <div class="model-config">
                    <div id="modelStatus" class="model-status"></div>
                    <label>Provider<input id="modelProvider" value="deepseek" /></label>
                    <label>Base URL<input id="modelBaseUrl" value="https://api.deepseek.com" /></label>
                    <label>Model<input id="modelName" value="deepseek-v4-flash" /></label>
                    <label>API Key<input id="modelApiKey" type="password" placeholder="留空则不修改" autocomplete="off" /></label>
                    <div class="switch-row"><span>启用 Text-to-SQL</span><input id="modelEnabled" type="checkbox" checked /></div>
                    <button class="primary" id="saveModelConfigBtn">保存配置</button>
                  </div>
                </div>
              </aside>
            </div>
          </section>

          <section id="teams" class="section">
            <div class="page-head">
              <div>
                <div class="eyebrow">Teams</div>
                <h1>球队管理</h1>
                <p class="page-desc">管理 NBA 球队信息，维护球队数据。</p>
              </div>
              <div class="status" id="teamStatus"></div>
            </div>
            <div class="teams-toolbar">
              <div class="search-field">
                <label>搜索</label>
                <span>⌕</span>
                <input id="teamSearch" placeholder="搜索球队名称或缩写" />
              </div>
              <div>
                <label>分区</label>
                <select id="teamConference"><option value="">全部</option><option value="East">东部</option><option value="West">西部</option></select>
              </div>
              <div>
                <label>赛区</label>
                <select id="teamDivision"><option value="">全部</option><option value="Atlantic">大西洋</option><option value="Central">中部</option><option value="Southeast">东南</option><option value="Northwest">西北</option><option value="Pacific">太平洋</option><option value="Southwest">西南</option></select>
              </div>
              <div>
                <label>球队状态</label>
                <select id="teamStatusFilter"><option value="">全部</option><option value="active">活跃</option><option value="inactive">停用</option><option value="favorite">收藏</option></select>
              </div>
              <div><label>统计范围</label><select id="teamStatScope"></select></div>
              <div><label>&nbsp;</label><button class="primary" id="newTeamBtn">＋ 新建球队</button></div>
              <div><label>&nbsp;</label><button id="importTeamsBtn">⇩ 导入数据</button></div>
            </div>
            <div id="teamsGrid" class="team-grid"></div>
            <div id="teamPager" class="team-pagination"></div>
          </section>

          <section id="teamDetail" class="section">
            <div class="page-head">
              <div>
                <div class="eyebrow">Team Detail</div>
                <h1>球队详情</h1>
                <p class="page-desc" id="teamDetailCrumb"><button class="crumb-link" id="teamDetailBackCrumb">球队管理</button> / 详情</p>
              </div>
              <div class="top-actions">
                <div id="teamDetailSeasonTypeToggle" class="segmented"></div>
                <select id="teamDetailSeasonSelect" style="width: 150px;"></select>
                <button id="backToTeamsBtn">返回球队</button>
              </div>
            </div>
            <div id="teamDetailContent"></div>
          </section>

          <section id="players" class="section">
            <div class="page-head">
              <div>
                <div class="eyebrow">Players</div>
                <h1>球员管理</h1>
                <p class="page-desc">按球队筛选、搜索、编辑球员主数据与中文别名。</p>
              </div>
              <div class="top-actions">
                <div id="playerSeasonTypeToggle" class="segmented"></div>
                <div class="status" id="playerStatus"></div>
              </div>
            </div>
            <div class="card">
              <div class="toolbar">
                <div><label>搜索球员</label><input id="playerSearch" placeholder="LeBron / 詹姆斯 / 老詹" /></div>
                <div><label>球队</label><select id="playerTeamFilter"></select></div>
                <div><label>范围</label><select id="activeOnly"><option value="true">仅现役</option><option value="false">全部</option></select></div>
                <div><label>统计</label><select id="playerStatScope"></select></div>
                <div><label>&nbsp;</label><button class="primary" id="refreshPlayersBtn">查询</button></div>
              </div>
              <div class="table-wrap"><table id="playersTable" class="player-table"></table></div>
            </div>
          </section>

          <section id="playerDetail" class="section">
            <div class="page-head">
              <div>
                <div class="eyebrow">Player Detail</div>
                <h1>球员详情</h1>
                <p class="page-desc" id="playerDetailCrumb"><button class="crumb-link" id="playerDetailBackCrumb">球员管理</button> / 详情</p>
              </div>
              <div class="top-actions">
                <div id="detailSeasonTypeToggle" class="segmented"></div>
                <select id="detailSeasonSelect" style="width: 150px;"></select>
                <button id="backToPlayersBtn">返回列表</button>
              </div>
            </div>
            <div id="playerDetailContent"></div>
          </section>

          <section id="imports" class="section">
            <div class="page-head">
              <div>
                <div class="eyebrow">Imports</div>
                <h1>数据导入与任务</h1>
                <p class="page-desc">统一管理 NBA 官方数据同步任务。已接入的任务可手动刷新，比赛类任务会在对应数据表建好后启用。</p>
              </div>
              <div class="status" id="importTaskStatus"></div>
            </div>
            <div class="card">
              <div class="panel-head">
                <div>
                  <div class="panel-title">定时任务中心</div>
                  <div class="panel-subtitle">当前以手动刷新为主，后续可接入系统定时执行</div>
                </div>
                <button id="refreshTasksBtn">刷新任务状态</button>
              </div>
              <div id="syncTaskGrid" class="sync-task-grid"></div>
              <div id="syncTaskHint" class="import-status"></div>
            </div>
            <div class="card" style="margin-top: 16px;">
              <div class="panel-head">
                <div>
                  <div class="panel-title">数据同步记录</div>
                  <div class="panel-subtitle">最近 50 次同步任务执行结果</div>
                </div>
                <button class="primary" id="refreshSyncBtn">刷新记录</button>
              </div>
              <div class="table-wrap"><table id="syncTable"></table></div>
            </div>
          </section>
        </main>
      </div>
    </div>

    <div class="drawer" id="teamDrawer">
      <div class="drawer-head"><div><div class="panel-title" id="teamDrawerTitle">编辑球队</div><div class="panel-subtitle">维护球队基础信息和别名</div></div><button class="ghost" data-close="teamDrawer">关闭</button></div>
      <form id="teamForm">
        <div><label>NBA Team ID</label><input name="nba_team_id" type="number" /></div>
        <div><label>中文名</label><input name="chinese_name" /></div>
        <div><label>英文全名</label><input name="full_name" /></div>
        <div><label>简称</label><input name="abbreviation" /></div>
        <div><label>城市</label><input name="city" /></div>
        <div><label>州/地区</label><input name="state" /></div>
        <div><label>昵称</label><input name="nickname" /></div>
        <div><label>成立年份</label><input name="year_founded" type="number" /></div>
        <div><label>联盟</label><input name="conference" /></div>
        <div><label>分区</label><input name="division" /></div>
        <div><label>状态</label><select name="is_active"><option value="true">活跃</option><option value="false">停用</option></select></div>
        <div class="wide"><label>别名</label><textarea name="aliases" placeholder="湖人 | zh | common"></textarea></div>
      </form>
      <div class="drawer-foot"><button data-close="teamDrawer">取消</button><button class="primary" id="saveTeamBtn">保存</button></div>
    </div>

    <div class="drawer" id="playerDrawer">
      <div class="drawer-head"><div><div class="panel-title" id="playerDrawerTitle">编辑球员</div><div class="panel-subtitle">原始值用于同步，中文视图只用于阅读辅助</div></div><button class="ghost" data-close="playerDrawer">关闭</button></div>
      <form id="playerForm">
        <input type="hidden" name="nba_player_id" />
        <div><label>英文名</label><input name="full_name" /></div>
        <div><label>中文名</label><input name="chinese_name" /></div>
        <div><label>名</label><input name="first_name" /></div>
        <div><label>姓</label><input name="last_name" /></div>
        <div><label>球队</label><select name="current_team_nba_id" id="playerTeamSelect"></select></div>
        <div><label>是否现役</label><select name="is_active"><option value="true">是</option><option value="false">否</option></select></div>
        <div><label>位置</label><input name="position" /></div>
        <div><label>号码</label><input name="jersey" /></div>
        <div><label>身高</label><input name="height" /></div>
        <div><label>体重</label><input name="weight" /></div>
        <div><label>生日</label><input name="birth_date" type="date" /></div>
        <div><label>国家</label><input name="country" /></div>
        <div class="wide"><label>学校</label><input name="school" /></div>
        <div class="wide"><label>最后归属</label><input name="last_affiliation" /></div>
        <div><label>状态</label><input name="roster_status" /></div>
        <div><label>NBA 年限</label><input name="season_exp" type="number" /></div>
        <div><label>起始年份</label><input name="from_year" type="number" /></div>
        <div><label>截至年份</label><input name="to_year" type="number" /></div>
        <div><label>选秀年份</label><input name="draft_year" /></div>
        <div><label>选秀轮次</label><input name="draft_round" /></div>
        <div><label>选秀顺位</label><input name="draft_number" /></div>
        <div><label>Slug</label><input name="player_slug" /></div>
        <div><label>Player Code</label><input name="player_code" /></div>
        <div class="wide"><label>别名</label><textarea name="aliases" placeholder="老詹 | zh | nickname"></textarea></div>
      </form>
      <div class="drawer-foot"><button data-close="playerDrawer">取消</button><button class="primary" id="savePlayerBtn">保存</button></div>
    </div>

    <script>
      const $ = (id) => document.getElementById(id);
      const state = {
        section: "dashboard",
        teams: [],
        players: [],
        summary: null,
        statsContext: { current_season: "2025-26", stat_scopes: [] },
        statScope: "season",
        statSeasonType: "Regular Season",
        syncTasks: [],
        syncRuns: [],
        queryMessages: [],
        queryHistory: JSON.parse(localStorage.getItem("hooplens_query_history") || "[]"),
        querySuggestions: [
          "2025-26赛季得分前10的球员是谁？",
          "湖人本赛季进攻效率是多少？",
          "本赛季球队防守效率前10是谁？",
          "詹姆斯生涯场均得分是多少？",
          "本赛季真实命中率最高的球员是谁？",
        ],
        modelConfig: null,
        language: "zh",
        theme: "dark",
        currentTeam: null,
        currentTeamPlayers: [],
        currentTeamStats: null,
        currentPlayer: null,
        currentPlayerAnthro: null,
        currentPlayerStats: null,
        playerBackSection: "players",
        teamPage: 1,
        teamPageSize: 9,
        teamFavorites: JSON.parse(localStorage.getItem("hooplens_team_favorites") || "[]"),
      };

      const teamProfiles = {
        ATL: { conference: "East", division: "Southeast", arena: "州立农业球馆", titles: 1 },
        BOS: { conference: "East", division: "Atlantic", arena: "TD花园球馆", titles: 18 },
        BKN: { conference: "East", division: "Atlantic", arena: "巴克莱中心", titles: 0 },
        CHA: { conference: "East", division: "Southeast", arena: "光谱中心", titles: 0 },
        CHI: { conference: "East", division: "Central", arena: "联合中心", titles: 6 },
        CLE: { conference: "East", division: "Central", arena: "火箭球馆", titles: 1 },
        DAL: { conference: "West", division: "Southwest", arena: "美国航空中心", titles: 1 },
        DEN: { conference: "West", division: "Northwest", arena: "鲍尔球馆", titles: 1 },
        DET: { conference: "East", division: "Central", arena: "小凯撒球馆", titles: 3 },
        GSW: { conference: "West", division: "Pacific", arena: "大通中心", titles: 7 },
        HOU: { conference: "West", division: "Southwest", arena: "丰田中心", titles: 2 },
        IND: { conference: "East", division: "Central", arena: "甘布里吉球馆", titles: 0 },
        LAC: { conference: "West", division: "Pacific", arena: "Intuit Dome", titles: 0 },
        LAL: { conference: "West", division: "Pacific", arena: "Crypto.com球馆", titles: 17 },
        MEM: { conference: "West", division: "Southwest", arena: "联邦快递广场", titles: 0 },
        MIA: { conference: "East", division: "Southeast", arena: "卡西亚中心", titles: 3 },
        MIL: { conference: "East", division: "Central", arena: "费哲论坛球馆", titles: 2 },
        MIN: { conference: "West", division: "Northwest", arena: "标靶中心", titles: 0 },
        NOP: { conference: "West", division: "Southwest", arena: "冰沙王中心", titles: 0 },
        NYK: { conference: "East", division: "Atlantic", arena: "麦迪逊广场花园", titles: 2 },
        OKC: { conference: "West", division: "Northwest", arena: "Paycom中心", titles: 1 },
        ORL: { conference: "East", division: "Southeast", arena: "起亚中心", titles: 0 },
        PHI: { conference: "East", division: "Atlantic", arena: "富国银行中心", titles: 3 },
        PHX: { conference: "West", division: "Pacific", arena: "足迹中心", titles: 0 },
        POR: { conference: "West", division: "Northwest", arena: "摩达中心", titles: 1 },
        SAC: { conference: "West", division: "Pacific", arena: "金一中心", titles: 1 },
        SAS: { conference: "West", division: "Southwest", arena: "弗罗斯特银行中心", titles: 5 },
        TOR: { conference: "East", division: "Atlantic", arena: "丰业银行体育馆", titles: 1 },
        UTA: { conference: "West", division: "Northwest", arena: "三角洲中心", titles: 0 },
        WAS: { conference: "East", division: "Southeast", arena: "第一资本球馆", titles: 1 },
      };

      const divisionZh = {
        Atlantic: "大西洋",
        Central: "中部",
        Southeast: "东南",
        Northwest: "西北",
        Pacific: "太平洋",
        Southwest: "西南",
      };

      const zh = {
        position: { "Forward": "前锋", "Guard": "后卫", "Center": "中锋", "Forward-Center": "前锋/中锋", "Center-Forward": "中锋/前锋", "Guard-Forward": "后卫/前锋", "Forward-Guard": "前锋/后卫" },
        roster: { "Active": "现役", "Inactive": "非现役" },
        country: { "USA": "美国", "Canada": "加拿大", "France": "法国", "Australia": "澳大利亚", "Germany": "德国", "Serbia": "塞尔维亚", "Spain": "西班牙", "Slovenia": "斯洛文尼亚", "Greece": "希腊", "Cameroon": "喀麦隆", "Nigeria": "尼日利亚", "Japan": "日本", "Brazil": "巴西" },
        player: { "LeBron James": "勒布朗·詹姆斯", "Stephen Curry": "斯蒂芬·库里", "Kevin Durant": "凯文·杜兰特", "Nikola Jokić": "尼古拉·约基奇", "Nikola Jokic": "尼古拉·约基奇", "Giannis Antetokounmpo": "扬尼斯·阿德托昆博", "Luka Dončić": "卢卡·东契奇", "Luka Doncic": "卢卡·东契奇", "Shai Gilgeous-Alexander": "谢伊·吉尔杰斯-亚历山大", "Jayson Tatum": "杰森·塔图姆", "Anthony Davis": "安东尼·戴维斯", "James Harden": "詹姆斯·哈登", "Kawhi Leonard": "科怀·伦纳德", "Paul George": "保罗·乔治", "Joel Embiid": "乔尔·恩比德", "Devin Booker": "德文·布克", "Donovan Mitchell": "多诺万·米切尔", "Damian Lillard": "达米安·利拉德", "Jimmy Butler III": "吉米·巴特勒", "Anthony Edwards": "安东尼·爱德华兹", "Ja Morant": "贾·莫兰特", "Trae Young": "特雷·杨", "Victor Wembanyama": "维克托·文班亚马", "Jalen Brunson": "杰伦·布伦森", "Tyrese Haliburton": "泰瑞斯·哈利伯顿", "Kyrie Irving": "凯里·欧文", "Jonathan Kuminga": "乔纳森·库明加", "Jalen Johnson": "杰伦·约翰逊" },
        tokens: { "LeBron": "勒布朗", "James": "詹姆斯", "Stephen": "斯蒂芬", "Curry": "库里", "Kevin": "凯文", "Durant": "杜兰特", "Anthony": "安东尼", "Davis": "戴维斯", "Jalen": "杰伦", "Jaylen": "杰伦", "Jayson": "杰森", "Johnson": "约翰逊", "Green": "格林", "Brown": "布朗", "Williams": "威廉姆斯", "Murray": "穆雷", "Mitchell": "米切尔", "George": "乔治", "Porter": "波特", "Thompson": "汤普森", "Smith": "史密斯", "Jones": "琼斯", "Jackson": "杰克逊", "Walker": "沃克", "Miller": "米勒", "Carter": "卡特", "Allen": "阿伦", "White": "怀特", "Young": "杨", "Barnes": "巴恩斯", "Bridges": "布里奇斯", "Kuminga": "库明加", "Wiggins": "威金斯", "Cunningham": "坎宁安", "Mobley": "莫布利", "Garland": "加兰", "Booker": "布克", "Edwards": "爱德华兹", "Jokić": "约基奇", "Dončić": "东契奇", "Wembanyama": "文班亚马", "Harden": "哈登", "Leonard": "伦纳德", "Lillard": "利拉德", "Embiid": "恩比德", "Butler": "巴特勒", "Morant": "莫兰特", "Haliburton": "哈利伯顿", "Brunson": "布伦森", "Irving": "欧文" }
      };

      const isZh = () => state.language === "zh";
      const esc = (value) => String(value ?? "").replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
      const json = async (url, options) => {
        const response = await fetch(url, options);
        if (!response.ok) throw new Error(await response.text());
        return response.json();
      };
      const aliasText = (aliases) => (aliases || []).map(item => `${item.alias} | ${item.language} | ${item.alias_type}`).join("\\n");
      const parseAliases = (text) => text.split("\\n").map(line => line.trim()).filter(Boolean).map(line => {
        const parts = line.split("|").map(item => item.trim());
        return { alias: parts[0], language: parts[1] || "zh", alias_type: parts[2] || "common" };
      });
      const height = (value) => {
        if (!value) return "";
        if (!isZh()) return value;
        const match = String(value).match(/^(\\d+)-(\\d+)$/);
        if (!match) return value;
        return `${Math.round((Number(match[1]) * 12 + Number(match[2])) * 2.54)} cm`;
      };
      const weight = (value) => {
        if (!value) return "";
        if (!isZh()) return value;
        const pounds = Number(value);
        return Number.isFinite(pounds) ? `${Math.round(pounds * 0.453592)} kg` : value;
      };
      const playerName = (player) => {
        if (!isZh()) return player.full_name;
        const zhAlias = (player.aliases || []).find(alias => alias.language === "zh");
        if (player.chinese_name || zhAlias?.alias || zh.player[player.full_name]) return player.chinese_name || zhAlias?.alias || zh.player[player.full_name];
        return player.full_name.split(/\\s+|-+/).filter(Boolean).map(part => zh.tokens[part] || part).join("·");
      };
      const teamName = (team) => isZh() ? (team?.chinese_name || team?.full_name || "") : (team?.full_name || "");
      const pos = (value) => isZh() ? (zh.position[value] || value || "") : (value || "");
      const country = (value) => isZh() ? (zh.country[value] || value || "") : (value || "");
      const roster = (value) => isZh() ? (zh.roster[value] || value || "") : (value || "");
      const findTeam = (nbaTeamId) => state.teams.find(team => String(team.nba_team_id) === String(nbaTeamId));
      const teamMeta = (team) => teamProfiles[team?.abbreviation] || {};
      const teamConference = (team) => team.conference || teamMeta(team).conference || "";
      const teamDivision = (team) => team.division || teamMeta(team).division || "";
      const teamDivisionLabel = (team) => isZh() ? (divisionZh[teamDivision(team)] || teamDivision(team) || "") : (teamDivision(team) || "");
      const logoUrl = (team) => `https://cdn.nba.com/logos/nba/${team.nba_team_id}/global/L/logo.svg`;
      const playerPhotoUrl = (player) => `https://cdn.nba.com/headshots/nba/latest/1040x760/${player.nba_player_id}.png`;
      const age = (birthDate) => {
        if (!birthDate) return "";
        const birth = new Date(birthDate);
        if (Number.isNaN(birth.getTime())) return "";
        const now = new Date();
        let years = now.getFullYear() - birth.getFullYear();
        const beforeBirthday = now.getMonth() < birth.getMonth() || (now.getMonth() === birth.getMonth() && now.getDate() < birth.getDate());
        if (beforeBirthday) years -= 1;
        return years;
      };
      const na = (value = "待采集") => `<span class="panel-subtitle">${value}</span>`;
      const inchesToCm = (value) => value === null || value === undefined ? "" : `${Math.round(Number(value) * 2.54)} cm`;
      const poundsToKg = (value) => value === null || value === undefined ? "" : `${Math.round(Number(value) * 0.453592)} kg`;
      const inchesToCmPrecise = (value) => {
        if (value === null || value === undefined || value === "") return "";
        const number = Number(value);
        if (!Number.isFinite(number)) return "";
        return `${(number * 2.54).toFixed(1).replace(/\\.0$/, "")} cm`;
      };
      const poundsToKgPrecise = (value) => {
        if (value === null || value === undefined || value === "") return "";
        const number = Number(value);
        if (!Number.isFinite(number)) return "";
        return `${(number * 0.453592).toFixed(1).replace(/\\.0$/, "")} kg`;
      };
      const rawInches = (value, ftInValue = "") => {
        if (ftInValue) return ftInValue;
        if (value === null || value === undefined || value === "") return "";
        return `${Number(value)} in`;
      };
      const anthroLength = (value, ftInValue = "") => isZh() ? inchesToCmPrecise(value) : rawInches(value, ftInValue);
      const anthroWeight = (value) => isZh() ? poundsToKgPrecise(value) : (value ? `${Number(value)} lb` : "");
      const fmtStat = (value, digits = 1) => value === null || value === undefined || value === "" ? "--" : Number(value).toFixed(digits).replace(/\\.0$/, "");
      const fmtPct = (value) => value === null || value === undefined || value === "" ? "--" : `${(Number(value) * 100).toFixed(1).replace(/\\.0$/, "")}%`;
      const selectedStats = (player) => player?.selected_stats || null;
      const seasonTypeLabel = () => state.statSeasonType === "Playoffs" ? "季后赛" : "常规赛";
      const statLabel = () => state.statScope === "career" ? "生涯" : `${state.statsContext.current_season} ${seasonTypeLabel()}`;
      const statMetric = (stats, key, digits = 1) => stats ? fmtStat(stats[key], digits) : "--";
      const statPct = (stats, key) => stats ? fmtPct(stats[key]) : "--";
      const advancedPrimary = (stats) => stats?.per !== null && stats?.per !== undefined ? fmtStat(stats.per, 1) : statMetric(stats, "pie", 3);
      const advancedPrimaryLabel = (stats) => stats?.per !== null && stats?.per !== undefined ? "PER" : "PIE";
      const statsNumber = (stats, key) => {
        const value = stats?.[key];
        const number = Number(value);
        return Number.isFinite(number) ? number : null;
      };
      const sumStats = (players, key) => {
        const values = players.map(player => statsNumber(selectedStats(player), key)).filter(value => value !== null);
        return values.length ? values.reduce((total, value) => total + value, 0) : null;
      };
      const avgStats = (players, key) => {
        const values = players.map(player => statsNumber(selectedStats(player), key)).filter(value => value !== null);
        return values.length ? values.reduce((total, value) => total + value, 0) / values.length : null;
      };
      const teamStatMetric = (stats, key, digits = 1) => stats ? fmtStat(stats[key], digits) : "--";
      const teamStatPct = (stats, key) => stats ? fmtPct(stats[key]) : "--";
      const metricDescriptions = {
        "FG%": "Field Goal Percentage，投篮命中率：命中数 / 出手数。",
        "TS%": "True Shooting Percentage，真实命中率：综合两分、三分和罚球效率的得分效率指标。",
        "USG%": "Usage Percentage，使用率：球员在场时以出手、罚球或失误终结回合的比例。",
        "PIE": "Player Impact Estimate，NBA 官方影响力估算：衡量球员在比赛总事件中的综合贡献占比。",
        "PER": "Player Efficiency Rating，球员效率值。NBA 官方接口当前未直接提供，本系统保留字段。",
        "进攻效率": "Offensive Rating，每 100 回合得分，衡量球队进攻效率。",
        "防守效率": "Defensive Rating，每 100 回合失分，数值越低通常代表防守越好。",
        "净效率": "Net Rating，每 100 回合净胜分，等于进攻效率减防守效率。",
        "助攻率": "Assist Percentage，球队进球中由助攻产生的比例。",
        "篮板率": "Rebound Percentage，球队可争抢篮板中实际拿到的比例。",
        "失误率": "Team Turnover Percentage，球队回合以失误结束的比例。",
        "节奏": "Pace，估算每 48 分钟回合数。",
      };
      const metricLabel = (label) => metricDescriptions[label]
        ? `<span class="metric-tip" data-tip="${esc(metricDescriptions[label])}" tabindex="0">${esc(label)}</span>`
        : esc(label);
      const draftText = (player) => {
        if (!player.draft_year) return "待采集";
        if (player.draft_year === "Undrafted") return "落选";
        const parts = [`${player.draft_year}年`];
        if (player.draft_round && player.draft_round !== "Undrafted") parts.push(`第${player.draft_round}轮`);
        if (player.draft_number && player.draft_number !== "Undrafted") parts.push(`第${player.draft_number}顺位`);
        return parts.join(" ");
      };

      function payload(form) {
        const data = {};
        for (const [key, value] of new FormData(form).entries()) {
          if (key === "nba_player_id") continue;
          if (key === "aliases") data[key] = parseAliases(value);
          else if (value === "") data[key] = null;
          else if (["season_exp", "from_year", "to_year", "current_team_nba_id", "nba_team_id", "year_founded"].includes(key)) data[key] = Number(value);
          else if (key === "is_active") data[key] = value === "true";
          else data[key] = value;
        }
        return data;
      }

      function route(section) {
        state.section = section;
        document.querySelectorAll(".section").forEach(node => node.classList.toggle("active", node.id === section));
        document.querySelectorAll(".nav button").forEach(node => node.classList.toggle("active", node.dataset.section === section));
        if (section === "players") loadPlayers();
        if (section === "imports") loadImports();
      }

      async function init() {
        [state.summary, state.teams, state.statsContext, state.syncTasks, state.syncRuns, state.modelConfig] = await Promise.all([
          json("/summary"),
          json("/admin/api/teams"),
          json("/admin/api/stats-context"),
          json("/admin/api/sync-tasks"),
          json("/sync-runs"),
          json("/admin/api/model-config"),
        ]);
        renderMetricCards();
        renderCoverage();
        renderStatScopeFilters();
        renderQuery();
        renderModelConfig();
        renderTeamFilters();
        renderTeams();
        renderSyncTasks();
        renderSyncTables();
        await loadPlayers();
      }

      function renderMetricCards() {
        const items = [
          ["总球员数", state.summary?.players || 0, "已入库 NBA 球员主数据"],
          ["现役球员", state.summary?.active_players || 0, "以 NBA roster status 为准"],
          ["总球队数", state.summary?.teams || 0, "现有 NBA 球队"],
          ["别名记录", (state.summary?.team_aliases || 0) + (state.summary?.player_aliases || 0), "中文搜索与问数基础"],
        ];
        $("metricCards").innerHTML = items.map(item => `<div class="card pad"><div class="metric-title">${item[0]}</div><div class="metric-value">${item[1]}</div><div class="metric-foot">${item[2]}</div></div>`).join("");
      }

      function renderCoverage() {
        const active = Math.max(1, state.summary?.active_players || 1);
        const rows = [
          ["球队中文名", state.teams.filter(team => team.chinese_name).length, state.teams.length],
          ["现役球员档案", state.summary?.active_players || 0, active],
          ["球员别名", state.summary?.player_aliases || 0, Math.max(1, state.summary?.players || 1)],
          ["球队别名", state.summary?.team_aliases || 0, Math.max(1, state.summary?.teams || 1)],
        ];
        $("coverageBars").innerHTML = rows.map(([name, value, total]) => {
          const pct = Math.min(100, Math.round(value / total * 100));
          return `<div class="bar-row"><div>${name}</div><div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div><div>${pct}%</div></div>`;
        }).join("");
      }

      function renderQuery() {
        renderQueryHistory();
        renderQuerySuggestions();
        const thread = $("queryThread");
        if (!state.queryMessages.length) {
          thread.innerHTML = `<div class="query-welcome">
            <h2>你好，我是你的 NBA 数据助手</h2>
            <p>可以问我球员排行、单个球员数据、球队高阶指标。当前采用本地规则和模板，结果可查看 SQL；更复杂的问题后续会交给可配置 Text-to-SQL 模型。</p>
            <div class="question-grid">${state.querySuggestions.slice(0, 4).map(question => `<button class="question-card" data-query-question="${esc(question)}">${esc(question)}</button>`).join("")}</div>
          </div>`;
          $("queryStatus").textContent = "等待提问";
          return;
        }
        thread.innerHTML = state.queryMessages.map(message => renderQueryMessage(message)).join("");
        thread.scrollTop = thread.scrollHeight;
        $("queryStatus").textContent = `${state.queryMessages.filter(item => item.role === "assistant").length} 条回答`;
      }

      function renderQueryMessage(message) {
        if (message.role === "user") {
          return `<div class="message-row user"><div class="message-bubble">${esc(message.text)}</div><div class="message-avatar">D</div></div>`;
        }
        const result = message.result;
        const rows = result.rows || [];
        const columns = result.columns || (rows[0] ? Object.keys(rows[0]) : []);
        return `<div class="message-row assistant">
          <div class="message-avatar">HL</div>
          <div class="message-bubble">
            <div>${esc(result.answer || "查询完成。")}</div>
            <div class="query-result-meta"><span class="badge">${esc(result.source || "rule")}</span><span class="badge muted">置信度 ${Math.round((result.confidence || 0) * 100)}%</span><span class="badge muted">${esc(result.intent || "unknown")}</span></div>
            ${result.model_error ? `<div class="panel-subtitle" style="margin-top:8px;">模型兜底失败：${esc(result.model_error)}</div>` : ""}
            ${renderQueryTable(columns, rows)}
            ${renderQueryChart(result.chart, rows)}
            <div class="query-result-actions">
              <button data-copy-result="${message.id}">复制表格</button>
              <button data-chart-placeholder="${message.id}">生成图表</button>
              <button data-toggle-sql="${message.id}">查看 SQL</button>
            </div>
            <div id="sql-${message.id}" class="sql-panel" style="display:none;">${esc(result.sql || "--")}</div>
          </div>
        </div>`;
      }

      function renderQueryTable(columns, rows) {
        if (!rows.length) return `<div class="empty-state" style="min-height: 120px; margin-top: 12px;">暂无结果</div>`;
        return `<div class="table-wrap" style="margin-top: 12px;"><table class="career-table"><thead><tr>${columns.map(column => `<th>${esc(column)}</th>`).join("")}</tr></thead><tbody>${rows.map(row => `<tr>${columns.map(column => `<td>${esc(row[column] ?? "--")}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
      }

      function renderQueryChart(chart, rows) {
        if (!chart || chart.type !== "bar" || !rows.length) {
          return `<div class="query-chart"><div class="panel-title">生成图表</div><div class="panel-subtitle">图表工作台模块接入后，可在这里生成可导出的图表。</div></div>`;
        }
        const x = chart.x;
        const y = chart.y;
        const values = rows.map(row => Number(row[y])).filter(Number.isFinite);
        const max = Math.max(...values, 1);
        return `<div class="query-chart"><div class="panel-title">${esc(chart.title || "图表预览")}</div>${rows.slice(0, 10).map(row => {
          const value = Number(row[y]);
          const width = Number.isFinite(value) ? Math.max(4, value / max * 100) : 0;
          return `<div class="query-chart-row"><div>${esc(row[x] || row["球员"] || row["球队"] || "")}</div><div><div class="query-chart-bar" style="width:${width}%"></div></div><div>${esc(row[y] ?? "--")}</div></div>`;
        }).join("")}</div>`;
      }

      function renderQueryHistory() {
        $("queryHistory").innerHTML = state.queryHistory.length
          ? state.queryHistory.slice(0, 8).map(question => `<button data-query-question="${esc(question)}">${esc(question)}</button>`).join("")
          : `<div class="panel-subtitle">暂无历史问题</div>`;
      }

      function renderQuerySuggestions() {
        $("querySuggestions").innerHTML = state.querySuggestions.map(question => `<button data-query-question="${esc(question)}">${esc(question)}</button>`).join("");
      }

      function renderModelConfig() {
        const config = state.modelConfig || {};
        $("modelProvider").value = config.provider || "deepseek";
        $("modelBaseUrl").value = config.base_url || "https://api.deepseek.com";
        $("modelName").value = config.model_name || "deepseek-v4-flash";
        $("modelEnabled").checked = config.enabled !== false;
        $("modelApiKey").value = "";
        $("modelStatus").innerHTML = [
          `<span class="badge">${config.enabled === false ? "disabled" : "enabled"}</span>`,
          `<span class="badge muted">${esc(config.model_name || "未配置模型")}</span>`,
          `<span class="badge muted">${config.api_key_configured ? `Key ${esc(config.api_key_masked || "")}` : "未配置 Key"}</span>`,
        ].join("");
      }

      async function loadModelConfig() {
        state.modelConfig = await json("/admin/api/model-config");
        renderModelConfig();
      }

      async function saveModelConfig() {
        $("queryStatus").textContent = "正在保存模型配置...";
        const payload = {
          enabled: $("modelEnabled").checked,
          provider: $("modelProvider").value.trim(),
          base_url: $("modelBaseUrl").value.trim(),
          model_name: $("modelName").value.trim(),
        };
        const apiKey = $("modelApiKey").value.trim();
        if (apiKey) payload.api_key = apiKey;
        state.modelConfig = await json("/admin/api/model-config", {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        renderModelConfig();
        $("queryStatus").textContent = "模型配置已保存";
      }

      function resultToTsv(result) {
        const rows = result.rows || [];
        const columns = result.columns || (rows[0] ? Object.keys(rows[0]) : []);
        return [columns.join("\\t"), ...rows.map(row => columns.map(column => row[column] ?? "").join("\\t"))].join("\\n");
      }

      async function submitQuery(question = $("queryInput").value.trim()) {
        if (!question) return;
        const id = Date.now();
        state.queryMessages.push({ id: `u-${id}`, role: "user", text: question });
        $("queryInput").value = "";
        $("queryStatus").textContent = "查询中...";
        renderQuery();
        try {
          const result = await json("/admin/api/query", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question }) });
          state.queryMessages.push({ id: `a-${id}`, role: "assistant", result });
          state.queryHistory = [question].concat(state.queryHistory.filter(item => item !== question)).slice(0, 20);
          localStorage.setItem("hooplens_query_history", JSON.stringify(state.queryHistory));
          if (result.suggestions?.length) state.querySuggestions = result.suggestions;
        } catch (error) {
          state.queryMessages.push({ id: `a-${id}`, role: "assistant", result: { answer: `查询失败：${error.message}`, source: "system", confidence: 0, intent: "error", columns: [], rows: [], sql: "-- error" } });
        }
        renderQuery();
      }

      function renderTeamFilters() {
        const options = ['<option value="">全部球队</option>'].concat(state.teams.map(team => `<option value="${team.nba_team_id}">${team.abbreviation} · ${esc(teamName(team))}</option>`)).join("");
        $("playerTeamFilter").innerHTML = options;
        $("playerTeamSelect").innerHTML = ['<option value="">无球队</option>'].concat(state.teams.map(team => `<option value="${team.nba_team_id}">${team.abbreviation} · ${esc(teamName(team))}</option>`)).join("");
      }

      function renderStatScopeFilters() {
        const scopes = state.statsContext.stat_scopes?.length
          ? state.statsContext.stat_scopes
          : [{ value: "season", label: `${state.statsContext.current_season} 赛季` }, { value: "career", label: "生涯" }];
        const options = scopes.map(scope => `<option value="${scope.value}" ${state.statScope === scope.value ? "selected" : ""}>${esc(scope.label)}</option>`).join("");
        $("teamStatScope").innerHTML = options;
        $("playerStatScope").innerHTML = options;
        $("detailSeasonSelect").innerHTML = options;
        $("teamDetailSeasonSelect").innerHTML = options;
        renderSeasonTypeToggles();
      }

      function renderSeasonTypeToggles() {
        const seasonTypes = (state.statsContext.season_types || [])
          .filter(item => item.value === "Regular Season" || item.value === "Playoffs")
          .sort((a, b) => (a.value === "Regular Season" ? 0 : 1) - (b.value === "Regular Season" ? 0 : 1));
        const shouldShow = state.statScope !== "career" && seasonTypes.length > 1;
        const html = shouldShow ? seasonTypes.map(item => `<button class="${state.statSeasonType === item.value ? "active" : ""}" data-season-type="${esc(item.value)}">${esc(item.label)}</button>`).join("") : "";
        $("playerSeasonTypeToggle").innerHTML = html;
        $("detailSeasonTypeToggle").innerHTML = html;
        $("teamDetailSeasonTypeToggle").innerHTML = html;
        $("playerSeasonTypeToggle").style.display = shouldShow ? "inline-flex" : "none";
        $("detailSeasonTypeToggle").style.display = shouldShow ? "inline-flex" : "none";
        $("teamDetailSeasonTypeToggle").style.display = shouldShow ? "inline-flex" : "none";
      }

      function renderTeams() {
        const search = $("teamSearch")?.value?.trim().toLowerCase() || "";
        const conf = $("teamConference")?.value || "";
        const division = $("teamDivision")?.value || "";
        const status = $("teamStatusFilter")?.value || "";
        let teams = state.teams.filter(team => {
          const text = `${team.full_name} ${team.chinese_name || ""} ${team.abbreviation} ${(team.aliases || []).map(alias => alias.alias).join(" ")}`.toLowerCase();
          const favorite = state.teamFavorites.includes(team.abbreviation);
          return (!search || text.includes(search))
            && (!conf || teamConference(team) === conf)
            && (!division || teamDivision(team) === division)
            && (!status || (status === "favorite" ? favorite : status === "active" ? team.is_active : !team.is_active));
        });
        teams = teams.sort((a, b) => teamConference(a).localeCompare(teamConference(b)) || a.abbreviation.localeCompare(b.abbreviation));
        const total = teams.length;
        const pageCount = Math.max(1, Math.ceil(total / state.teamPageSize));
        state.teamPage = Math.min(state.teamPage, pageCount);
        const start = (state.teamPage - 1) * state.teamPageSize;
        const pageTeams = teams.slice(start, start + state.teamPageSize);
        $("teamsGrid").innerHTML = pageTeams.length
          ? pageTeams.map(team => renderTeamCard(team)).join("")
          : `<div class="empty-state" style="grid-column: 1 / -1;">没有匹配的球队</div>`;
        renderTeamPager(total, pageCount);
        $("teamStatus").textContent = `共 ${total} 支球队`;
      }

      function renderTeamCard(team) {
        const meta = teamMeta(team);
        const favorite = state.teamFavorites.includes(team.abbreviation);
        const activeText = team.is_active ? "活跃" : "停用";
        return `
          <article class="team-card">
            <button class="team-star" title="收藏" data-favorite-team="${team.abbreviation}">${favorite ? "★" : "☆"}</button>
            <div class="team-card-head">
              <img class="team-logo" src="${logoUrl(team)}" alt="${esc(team.full_name)} logo" onerror="this.replaceWith(Object.assign(document.createElement('div'), { className: 'team-logo-fallback', textContent: '${team.abbreviation}' }))" />
              <div>
                <div class="team-name"><button data-view-team="${team.nba_team_id}">${esc(teamName(team))}<span class="abbr">${team.abbreviation}</span></button></div>
                <div class="team-en">${esc(team.full_name)}</div>
              </div>
            </div>
            <div class="team-meta">
              <div class="team-meta-row"><span class="team-meta-label">分区：</span><span>${teamConference(team) === "West" ? "西部" : "东部"}</span></div>
              <div class="team-meta-row"><span class="team-meta-label">赛区：</span><span>${esc(teamDivisionLabel(team))}</span></div>
              <div class="team-meta-row"><span class="team-meta-label">成立于：</span><span>${esc(team.year_founded || "")}年</span></div>
              <div class="team-meta-row"><span class="team-meta-label">主场：</span><span>${esc(meta.arena || "待补充")}</span></div>
              <div class="team-meta-row"><span class="team-meta-label">总冠军：</span><span>${meta.titles ?? 0}次</span></div>
            </div>
            <div class="team-card-foot">
              <span class="badge"><span style="margin-right: 6px;">●</span>${activeText}</span>
              <div class="team-actions">
                <button class="icon-button" title="编辑" data-edit-team="${team.nba_team_id}">✎</button>
                <button class="icon-button" title="详情" data-team-stats="${team.nba_team_id}">▥</button>
                <button class="icon-button" title="更多" data-team-more="${team.nba_team_id}">•••</button>
              </div>
            </div>
          </article>`;
      }

      function renderTeamPager(total, pageCount) {
        const pages = Array.from({ length: pageCount }, (_, index) => index + 1);
        $("teamPager").innerHTML = `
          <span>共 ${total} 支球队</span>
          <button class="page-button" data-team-page="${Math.max(1, state.teamPage - 1)}">‹</button>
          ${pages.map(page => `<button class="page-button ${page === state.teamPage ? "active" : ""}" data-team-page="${page}">${page}</button>`).join("")}
          <button class="page-button" data-team-page="${Math.min(pageCount, state.teamPage + 1)}">›</button>
          <select id="teamPageSize" style="width: 120px;"><option value="9" ${state.teamPageSize === 9 ? "selected" : ""}>9 条/页</option><option value="12" ${state.teamPageSize === 12 ? "selected" : ""}>12 条/页</option><option value="30" ${state.teamPageSize === 30 ? "selected" : ""}>30 条/页</option></select>
          <span>跳至</span><input id="teamJumpPage" style="width: 58px;" value="${state.teamPage}" /><span>页</span>`;
      }

      async function loadPlayers() {
        const params = new URLSearchParams({
          active_only: $("activeOnly").value,
          search: $("playerSearch").value,
          stat_scope: state.statScope,
          stat_season: state.statsContext.current_season,
          season_type: state.statSeasonType,
          limit: "500",
        });
        if ($("playerTeamFilter").value) params.set("team_nba_id", $("playerTeamFilter").value);
        $("playerStatus").textContent = "加载中...";
        state.players = await json(`/admin/api/players?${params}`);
        renderPlayers();
        $("playerStatus").textContent = `${state.players.length} 名球员`;
      }

      function renderPlayers() {
        $("playersTable").innerHTML = `
          <thead><tr><th style="width: 210px;">球员</th><th style="width: 110px;">球队</th><th style="width: 80px;">位置</th><th style="width: 125px;">身高/体重</th><th style="width: 112px;">出生日期</th><th>得分</th><th>篮板</th><th>助攻</th><th>盖帽</th><th>${metricLabel("TS%")}</th><th>${metricLabel("USG%")}</th><th>${metricLabel(advancedPrimaryLabel())}</th><th style="width: 86px;">状态</th><th style="width: 120px; text-align: right;">操作</th></tr></thead>
          <tbody>${state.players.map(player => {
            const team = state.teams.find(item => item.abbreviation === player.current_team_abbreviation);
            const stats = selectedStats(player);
            return `<tr>
              <td><div class="player-cell"><img class="headshot" src="${playerPhotoUrl(player)}" alt="${esc(player.full_name)}" onerror="this.src='https://cdn.nba.com/headshots/nba/latest/1040x760/fallback.png'; this.style.display='none';" /><div><button class="player-link" data-view-player="${player.nba_player_id}"><strong>${esc(playerName(player))}</strong></button><br><span class="panel-subtitle">${esc(player.full_name)}</span></div></div></td>
              <td>${team ? `<img class="team-mini" src="${logoUrl(team)}" alt="${team.abbreviation}" />` : ""}${esc(player.current_team_abbreviation || "")}</td>
              <td>${esc(pos(player.position))}</td>
              <td>${esc(height(player.height))} / ${esc(weight(player.weight))}</td>
              <td>${esc(player.birth_date || "")}</td>
              <td>${esc(statMetric(stats, "pts"))}</td>
              <td>${esc(statMetric(stats, "reb"))}</td>
              <td>${esc(statMetric(stats, "ast"))}</td>
              <td>${esc(statMetric(stats, "blk"))}</td>
              <td>${esc(statPct(stats, "ts_pct"))}</td>
              <td>${esc(statPct(stats, "usg_pct"))}</td>
              <td>${esc(advancedPrimary(stats))}</td>
              <td><span class="badge ${player.is_active ? "" : "muted"}">${esc(roster(player.roster_status || (player.is_active ? "Active" : "Inactive")))}</span></td>
              <td><div class="ops"><button class="icon-button" title="详情" data-view-player="${player.nba_player_id}">▥</button><button class="icon-button" title="编辑" data-edit-player="${player.nba_player_id}">✎</button><button class="icon-button" title="更多" data-view-player="${player.nba_player_id}">•••</button></div></td>
            </tr>`;
          }).join("")}</tbody>`;
      }

      async function openTeamDetail(teamId) {
        const team = findTeam(teamId);
        if (!team) return;
        state.currentTeam = team;
        state.currentTeamPlayers = [];
        state.currentTeamStats = null;
        $("teamDetailCrumb").innerHTML = `<button class="crumb-link" id="teamDetailBackCrumb">球队管理</button> / ${esc(teamName(team))}`;
        $("teamDetailContent").innerHTML = `<div class="card"><div class="empty-state">正在加载 ${esc(teamName(team))} 阵容...</div></div>`;
        route("teamDetail");
        const params = new URLSearchParams({
          active_only: "true",
          team_nba_id: team.nba_team_id,
          stat_scope: state.statScope,
          stat_season: state.statsContext.current_season,
          season_type: state.statSeasonType,
          limit: "1000",
        });
        const statsParams = new URLSearchParams({
          stat_season: state.statsContext.current_season,
          season_type: state.statSeasonType,
        });
        const [players, teamStats] = await Promise.all([
          json(`/admin/api/players?${params}`),
          json(`/admin/api/teams/${team.nba_team_id}/stats?${statsParams}`).catch(() => null),
        ]);
        state.currentTeamPlayers = players;
        state.currentTeamStats = teamStats;
        renderTeamDetail(team, state.currentTeamPlayers, state.currentTeamStats);
      }

      function renderTeamDetail(team, players = [], teamStats = null) {
        const meta = teamMeta(team);
        const favorite = state.teamFavorites.includes(team.abbreviation);
        const sortedPlayers = [...players].sort((a, b) => (statsNumber(selectedStats(b), "pts") || 0) - (statsNumber(selectedStats(a), "pts") || 0) || playerName(a).localeCompare(playerName(b)));
        const topPlayers = sortedPlayers.slice(0, 8);
        const playersWithStats = players.filter(player => selectedStats(player)).length;
        const totalPts = sumStats(players, "pts");
        const totalReb = sumStats(players, "reb");
        const totalAst = sumStats(players, "ast");
        const totalBlk = sumStats(players, "blk");
        const avgTs = avgStats(players, "ts_pct");
        const avgUsg = avgStats(players, "usg_pct");
        const avgImpact = avgStats(players, "pie");
        const stripItems = [
          ["胜负", teamStats ? `${teamStats.w ?? "--"}-${teamStats.l ?? "--"}` : "--", teamStats ? `胜率 ${teamStatPct(teamStats, "w_pct")}` : "球队高阶待同步"],
          [metricLabel("进攻效率"), teamStatMetric(teamStats, "off_rating"), "每100回合得分"],
          [metricLabel("防守效率"), teamStatMetric(teamStats, "def_rating"), "每100回合失分"],
          [metricLabel("净效率"), teamStatMetric(teamStats, "net_rating"), "每100回合净胜分"],
          [metricLabel("助攻率"), teamStatPct(teamStats, "ast_pct"), `助攻比 ${teamStatMetric(teamStats, "ast_ratio")}`],
          [metricLabel("篮板率"), teamStatPct(teamStats, "reb_pct"), `前场 ${teamStatPct(teamStats, "oreb_pct")}`],
          [metricLabel("TS%"), teamStatPct(teamStats, "ts_pct"), `eFG% ${teamStatPct(teamStats, "efg_pct")}`],
          [metricLabel("节奏"), teamStatMetric(teamStats, "pace"), teamStats ? `PIE ${teamStatMetric(teamStats, "pie", 3)}` : "球队高阶待同步"],
        ];
        const factItems = [
          ["成立于", team.year_founded ? `${team.year_founded}年` : "待补充"],
          ["主场", meta.arena || "待补充"],
          ["总冠军", `${meta.titles ?? 0}次`],
          ["联盟", teamConference(team) === "West" ? "西部" : "东部"],
          ["赛区", teamDivisionLabel(team) || "待补充"],
        ];
        const intro = `${teamName(team)}是 NBA ${teamConference(team) === "West" ? "西部" : "东部"}${teamDivisionLabel(team) ? `${teamDivisionLabel(team)}赛区` : ""}球队。当前页面优先展示已入库的球队主数据、阵容名单和球员统计摘要；战绩、新闻和比赛趋势会在球队比赛数据表完善后接入。`;
        $("teamDetailCrumb").innerHTML = `<button class="crumb-link" id="teamDetailBackCrumb">球队管理</button> / ${esc(teamName(team))}`;
        $("teamDetailContent").innerHTML = `
          <div class="team-detail-hero">
            <div class="card team-identity">
              <div class="team-identity-inner">
                <img class="team-detail-logo" src="${logoUrl(team)}" alt="${esc(team.full_name)} logo" onerror="this.replaceWith(Object.assign(document.createElement('div'), { className: 'team-logo-fallback', textContent: '${team.abbreviation}' }))" />
                <div>
                  <div class="team-detail-title"><h2>${esc(teamName(team))}</h2><span class="abbr">${esc(team.abbreviation)}</span><span class="badge ${team.is_active ? "" : "muted"}">${team.is_active ? "活跃" : "停用"}</span><button class="team-star" style="position:static;" data-detail-favorite-team="${team.abbreviation}">${favorite ? "★" : "☆"}</button></div>
                  <div class="team-en">${esc(team.full_name)}</div>
                  <div class="team-line" style="margin-top: 12px;">NBA ${teamConference(team) === "West" ? "西部联盟" : "东部联盟"} · ${esc(teamDivisionLabel(team) || "待补充分区")}</div>
                  <div class="team-facts">${factItems.map(([label, value]) => `<div class="team-fact"><div class="team-fact-value">${esc(value)}</div><div class="team-fact-label">${esc(label)}</div></div>`).join("")}</div>
                </div>
              </div>
            </div>
            <div class="card team-intro-card">
              <div class="panel-head"><div><div class="panel-title">球队简介</div><div class="panel-subtitle">基于当前主数据库</div></div><button data-edit-team="${team.nba_team_id}">编辑资料</button></div>
              <div class="team-intro-body">
                <div>
                  <p class="page-desc" style="margin-top: 0;">${esc(intro)}</p>
                  <div class="panel-subtitle" style="margin-top: 12px;">高阶数据状态</div>
                  <div style="margin-top: 5px;">${teamStats ? `${esc(teamStats.season_id)} ${esc(teamStats.season_type)} 已同步` : "未同步，可在数据导入模块执行“球队高阶数据”任务"}</div>
                  <div class="panel-subtitle" style="margin-top: 16px;">NBA 官方球队页</div>
                  <div style="margin-top: 5px;">nba.com/${esc(team.abbreviation.toLowerCase())}</div>
                </div>
                <div class="team-arena-art" aria-label="arena placeholder"></div>
              </div>
            </div>
          </div>
          <div class="card team-detail-strip">
            ${stripItems.map(([label, value, foot]) => `<div class="stat-box"><div><div class="stat-value">${esc(value)}</div><div class="stat-label">${label}</div><div class="panel-subtitle">${esc(foot)}</div></div></div>`).join("")}
          </div>
          <div class="detail-tabs"><span class="active">概览</span><span>赛季数据</span><span>比赛日志</span><span>阵容</span><span>球员统计</span><span>荣誉历史</span></div>
          <div class="team-section-grid">
            <div class="card">
              <div class="panel-head"><div><div class="panel-title">当前阵容</div><div class="panel-subtitle">点击球员进入球员详情</div></div><button data-team-members="${team.nba_team_id}">查看完整球员表</button></div>
              <div class="team-roster-grid">
                ${topPlayers.length ? topPlayers.map(player => {
                  const stats = selectedStats(player);
                  return `<div class="roster-card">
                    <img class="headshot" src="${playerPhotoUrl(player)}" alt="${esc(player.full_name)}" onerror="this.style.display='none';" />
                    <div>
                      <button class="player-link" data-view-player="${player.nba_player_id}"><strong>${esc(playerName(player))}</strong></button>
                      <div class="roster-meta">${esc(player.full_name)} · ${esc(pos(player.position) || "位置待补充")} · ${esc(player.jersey ? `#${player.jersey}` : "号码待补充")}</div>
                    </div>
                    <div style="text-align:right;"><div class="stat-value" style="font-size:18px;">${esc(statMetric(stats, "pts"))}</div><div class="stat-label">得分</div></div>
                  </div>`;
                }).join("") : `<div class="empty-state" style="grid-column:1 / -1;">当前阵容待采集</div>`}
              </div>
            </div>
            <div class="card">
              <div class="panel-head"><div><div class="panel-title">核心球员统计</div><div class="panel-subtitle">${esc(statLabel())}</div></div></div>
              <div class="table-wrap"><table class="career-table"><thead><tr><th>球员</th><th>位置</th><th>得分</th><th>篮板</th><th>助攻</th><th>${metricLabel("TS%")}</th></tr></thead><tbody>
                ${topPlayers.length ? topPlayers.map(player => {
                  const stats = selectedStats(player);
                  return `<tr><td><button class="player-link" data-view-player="${player.nba_player_id}">${esc(playerName(player))}</button></td><td>${esc(pos(player.position))}</td><td>${esc(statMetric(stats, "pts"))}</td><td>${esc(statMetric(stats, "reb"))}</td><td>${esc(statMetric(stats, "ast"))}</td><td>${esc(statPct(stats, "ts_pct"))}</td></tr>`;
                }).join("") : `<tr><td colspan="6" style="text-align:center;color:var(--muted);">球员统计待采集</td></tr>`}
              </tbody></table></div>
            </div>
          </div>
          <div class="team-placeholder-grid">
            <div class="card"><div class="panel-head"><div><div class="panel-title">球队高阶指标</div><div class="panel-subtitle">NBA LeagueDashTeamStats · Advanced</div></div></div><div class="stat-strip" style="grid-template-columns: repeat(4, 1fr);">
              ${[
                [metricLabel("失误率"), teamStatPct(teamStats, "tm_tov_pct")],
                ["投篮命中率", teamStatPct(teamStats, "fg_pct")],
                ["三分命中率", teamStatPct(teamStats, "fg3_pct")],
                ["罚球命中率", teamStatPct(teamStats, "ft_pct")],
              ].map(([label, value]) => `<div class="stat-box"><div><div class="stat-value" style="font-size:18px;">${esc(value)}</div><div class="stat-label">${label}</div></div></div>`).join("")}
            </div></div>
            <div class="card"><div class="panel-head"><div><div class="panel-title">赛季战绩趋势</div><div class="panel-subtitle">球队比赛日志接入后展示折线趋势</div></div></div><div class="trend-placeholder">暂无逐场球队比赛数据</div></div>
          </div>`;
      }

      async function loadSyncRuns() {
        state.syncRuns = await json("/sync-runs");
        renderSyncTables();
      }

      async function loadSyncTasks() {
        state.syncTasks = await json("/admin/api/sync-tasks");
        renderSyncTasks();
      }

      async function loadImports() {
        await Promise.all([loadSyncTasks(), loadSyncRuns()]);
      }

      function syncStatusBadge(run) {
        if (!run) return `<span class="badge muted">未执行</span>`;
        return `<span class="badge ${run.status === "success" ? "" : "muted"}">${esc(run.status)}</span>`;
      }

      function renderSyncTasks() {
        const tasks = state.syncTasks || [];
        $("syncTaskGrid").innerHTML = tasks.map(task => {
          const latest = task.latest_run;
          const disabled = !task.enabled;
          const latestText = latest
            ? `${esc(latest.finished_at || latest.started_at || "")} · ${esc(latest.rows_upserted)} 条`
            : "暂无执行记录";
          return `<div class="sync-task-card ${disabled ? "disabled" : ""}">
            <div class="sync-task-head">
              <div>
                <div class="sync-task-title">${esc(task.name)}</div>
                <div class="panel-subtitle">${esc(task.category)} · ${esc(task.frequency)}</div>
              </div>
              ${disabled ? `<span class="badge muted">待接入</span>` : syncStatusBadge(latest)}
            </div>
            <div>
              <div class="sync-task-desc">${esc(task.description)}</div>
              <div class="sync-task-meta" style="margin-top: 12px;">
                <div>来源：${esc(task.source)}</div>
                <div>最近：${latestText}</div>
                ${latest?.message ? `<div>消息：${esc(latest.message)}</div>` : ""}
              </div>
            </div>
            <div class="sync-task-foot">
              <span class="panel-subtitle">${esc((task.job_names || []).join(" / "))}</span>
              <button class="${disabled ? "" : "primary"}" data-run-sync-task="${esc(task.id)}" ${disabled ? "disabled" : ""}>${disabled ? "待建表" : "手动刷新"}</button>
            </div>
          </div>`;
        }).join("");
        $("syncTaskHint").textContent = tasks.filter(task => task.enabled).length
          ? "提示：球员档案和静态天赋任务会访问 NBA 官方接口，执行时间可能较长。"
          : "";
      }

      async function runSyncTask(taskId) {
        const task = (state.syncTasks || []).find(item => item.id === taskId);
        $("importTaskStatus").className = "status";
        $("importTaskStatus").textContent = `${task?.name || taskId} 执行中...`;
        document.querySelectorAll("[data-run-sync-task]").forEach(button => button.disabled = true);
        try {
          const result = await json(`/admin/api/sync-tasks/${taskId}/run`, { method: "POST" });
          $("importTaskStatus").textContent = `${task?.name || taskId} 完成：${result.rows_upserted} 条`;
          await Promise.all([loadSyncTasks(), loadSyncRuns(), json("/summary").then(summary => { state.summary = summary; renderMetricCards(); renderCoverage(); })]);
        } catch (error) {
          $("importTaskStatus").className = "status error";
          $("importTaskStatus").textContent = `${task?.name || taskId} 失败：${error.message}`;
          renderSyncTasks();
        } finally {
          document.querySelectorAll("[data-run-sync-task]").forEach(button => {
            const item = (state.syncTasks || []).find(task => task.id === button.dataset.runSyncTask);
            button.disabled = !item?.enabled;
          });
        }
      }

      function renderSyncTables() {
        const html = `
          <thead><tr><th>任务</th><th>状态</th><th>开始时间</th><th>完成时间</th><th>记录数</th><th>消息</th></tr></thead>
          <tbody>${(state.syncRuns || []).map(run => `<tr><td>${esc(run.job_name)}</td><td><span class="badge ${run.status === "success" ? "" : "muted"}">${esc(run.status)}</span></td><td>${esc(run.started_at || "")}</td><td>${esc(run.finished_at || "")}</td><td>${esc(run.rows_upserted)}</td><td>${esc(run.message || "")}</td></tr>`).join("")}</tbody>`;
        $("syncTable").innerHTML = html;
        $("dashboardSyncTable").innerHTML = html;
      }

      function openDrawer(id) { $(id).classList.add("open"); }
      function closeDrawer(id) { $(id).classList.remove("open"); }

      function openTeam(teamId) {
        const team = findTeam(teamId);
        if (!team) return;
        state.currentTeam = team;
        $("teamDrawerTitle").textContent = `编辑 ${teamName(team)}`;
        const form = $("teamForm");
        for (const field of ["nba_team_id", "chinese_name", "full_name", "abbreviation", "city", "state", "nickname", "year_founded", "conference", "division"]) form.elements[field].value = team[field] || "";
        form.elements.conference.value = team.conference || teamMeta(team).conference || "";
        form.elements.division.value = team.division || teamMeta(team).division || "";
        form.elements.is_active.value = team.is_active ? "true" : "false";
        form.elements.aliases.value = aliasText(team.aliases);
        openDrawer("teamDrawer");
      }

      function openNewTeam() {
        state.currentTeam = null;
        $("teamDrawerTitle").textContent = "新建球队";
        $("teamForm").reset();
        $("teamForm").elements.is_active.value = "true";
        openDrawer("teamDrawer");
      }

      function openPlayer(playerId) {
        const player = state.players.find(item => String(item.nba_player_id) === String(playerId));
        if (!player) return;
        state.currentPlayer = player;
        $("playerDrawerTitle").textContent = `编辑 ${playerName(player)}`;
        const form = $("playerForm");
        for (const field of ["nba_player_id", "full_name", "chinese_name", "first_name", "last_name", "position", "jersey", "height", "weight", "birth_date", "country", "school", "last_affiliation", "roster_status", "season_exp", "from_year", "to_year", "draft_year", "draft_round", "draft_number", "player_slug", "player_code"]) {
          if (form.elements[field]) form.elements[field].value = player[field] ?? "";
        }
        form.elements.current_team_nba_id.value = player.current_team_nba_id || "";
        form.elements.is_active.value = player.is_active ? "true" : "false";
        form.elements.aliases.value = aliasText(player.aliases);
        renderTranslationNotes();
        openDrawer("playerDrawer");
      }

      async function openPlayerDetail(playerId, backSection = state.section === "teamDetail" ? "teamDetail" : "players") {
        const player = state.players.find(item => String(item.nba_player_id) === String(playerId))
          || state.currentTeamPlayers.find(item => String(item.nba_player_id) === String(playerId));
        if (!player) return;
        state.currentPlayer = player;
        state.playerBackSection = backSection;
        let anthro = null;
        let stats = null;
        try {
          anthro = await json(`/admin/api/players/${player.nba_player_id}/draft-combine-anthro`);
        } catch (error) {
          anthro = null;
        }
        try {
          const params = new URLSearchParams({ stat_scope: state.statScope, stat_season: state.statsContext.current_season, season_type: state.statSeasonType });
          stats = await json(`/admin/api/players/${player.nba_player_id}/stats?${params}`);
        } catch (error) {
          stats = null;
        }
        state.currentPlayerAnthro = anthro;
        state.currentPlayerStats = stats;
        renderPlayerDetail(player, anthro, stats);
        route("playerDetail");
      }

      function renderStaticTalent(anthro) {
        if (!anthro) {
          return `<div class="card"><div class="panel-head"><div><div class="panel-title">静态天赋</div><div class="panel-subtitle">NBA Draft Combine Anthro</div></div></div><div class="empty-state">暂无联合试训体测数据</div></div>`;
        }
        const items = [
          ["裸足身高", anthroLength(anthro.height_wo_shoes, anthro.height_wo_shoes_ft_in)],
          ["穿鞋身高", anthroLength(anthro.height_w_shoes, anthro.height_w_shoes_ft_in)],
          ["体重", anthroWeight(anthro.weight)],
          ["臂展", anthroLength(anthro.wingspan, anthro.wingspan_ft_in)],
          ["站立摸高", anthroLength(anthro.standing_reach, anthro.standing_reach_ft_in)],
          ["体脂率", anthro.body_fat_pct ? `${anthro.body_fat_pct}%` : ""],
          ["手长", anthroLength(anthro.hand_length)],
          ["手宽", anthroLength(anthro.hand_width)],
        ];
        return `<div class="card">
          <div class="panel-head"><div><div class="panel-title">静态天赋</div><div class="panel-subtitle">NBA Draft Combine Anthro · ${esc(anthro.season_year)}</div></div></div>
          <div class="stat-strip" style="grid-template-columns: repeat(4, 1fr);">
            ${items.map(([label, value]) => `<div class="stat-box"><div><div class="stat-value" style="font-size: 17px;">${esc(value || "--")}</div><div class="stat-label">${label}</div></div></div>`).join("")}
          </div>
        </div>`;
      }

      function renderSeasonRows(statsBundle) {
        const rows = statsBundle?.seasons || [];
        if (!rows.length) return `<tr><td colspan="11" style="text-align:center;color:var(--muted);">赛季统计待采集</td></tr>`;
        return rows.map(row => `<tr>
          <td>${esc(row.season_id)}</td>
          <td>${esc(row.team_abbreviation || "")}</td>
          <td>${esc(row.gp ?? "--")}</td>
          <td>${esc(statMetric(row, "pts"))}</td>
          <td>${esc(statMetric(row, "reb"))}</td>
          <td>${esc(statMetric(row, "ast"))}</td>
          <td>${esc(statMetric(row, "blk"))}</td>
          <td>${esc(statPct(row, "fg_pct"))}</td>
          <td>${esc(statPct(row, "ts_pct"))}</td>
          <td>${esc(statPct(row, "usg_pct"))}</td>
          <td>${esc(advancedPrimary(row))}</td>
        </tr>`).join("");
      }

      function renderPlayerDetail(player, anthro, statsBundle = null) {
        const team = state.teams.find(item => item.abbreviation === player.current_team_abbreviation);
        const playerAge = age(player.birth_date);
        const stats = statsBundle?.selected || selectedStats(player);
        const careerStats = statsBundle?.career || null;
        const statSubtitle = `${statLabel()} · ${stats ? "已同步" : "待同步"}`;
        const primaryStats = [
          ["得分", statMetric(stats, "pts")],
          ["篮板", statMetric(stats, "reb")],
          ["助攻", statMetric(stats, "ast")],
          ["抢断", statMetric(stats, "stl")],
          ["盖帽", statMetric(stats, "blk")],
          [advancedPrimaryLabel(stats), advancedPrimary(stats)],
        ];
        const subStats = [
          ["投篮命中率", statPct(stats, "fg_pct")],
          ["三分命中率", statPct(stats, "fg3_pct")],
          ["罚球命中率", statPct(stats, "ft_pct")],
          ["真实命中率", statPct(stats, "ts_pct")],
          ["使用率", statPct(stats, "usg_pct")],
        ];
        const backLabel = state.playerBackSection === "teamDetail" && state.currentTeam ? teamName(state.currentTeam) : "球员管理";
        $("playerDetailCrumb").innerHTML = `<button class="crumb-link" id="playerDetailBackCrumb">${esc(backLabel)}</button> / ${esc(playerName(player))}`;
        $("playerDetailContent").innerHTML = `
          <div class="detail-top">
            <div class="card profile-hero">
              <div class="profile-bg"></div>
              <div class="profile-body">
                <img class="profile-photo" src="${playerPhotoUrl(player)}" alt="${esc(player.full_name)}" onerror="this.style.display='none';" />
                <div class="profile-info">
                  <h2>${esc(playerName(player))}</h2>
                  <div class="team-line">${esc(player.full_name)}</div>
                  <div class="team-line">${team ? `<img class="team-mini" src="${logoUrl(team)}" alt="${team.abbreviation}" />` : ""}${esc(player.current_team_abbreviation || "")} ${team ? esc(teamName(team)) : ""}</div>
                  <div class="bio-grid">
                    <span class="bio-label">号码</span><span>${esc(player.jersey || "待补充")}</span>
                    <span class="bio-label">位置</span><span>${esc(pos(player.position))}</span>
                    <span class="bio-label">出生日期</span><span>${esc(player.birth_date || "待补充")}${playerAge ? ` (${playerAge}岁)` : ""}</span>
                    <span class="bio-label">身高 / 体重</span><span>${esc(height(player.height))} / ${esc(weight(player.weight))}</span>
                    <span class="bio-label">选秀</span><span>${esc(draftText(player))}</span>
                    <span class="bio-label">来自</span><span>${esc(player.school || player.country || "待补充")}</span>
                    <span class="bio-label">NBA 年限</span><span>${player.season_exp ?? "待补充"}</span>
                  </div>
                </div>
              </div>
            </div>
            <div class="card">
              <div class="panel-head"><div><div class="panel-title">${state.statScope === "career" ? "生涯场均数据" : "赛季场均数据"}</div><div class="panel-subtitle">${esc(statSubtitle)}</div></div></div>
              <div class="stat-strip">
                ${primaryStats.map(([label, value]) => `<div class="stat-box"><div><div class="stat-value">${esc(value)}</div><div class="stat-label">${metricLabel(label)}</div></div></div>`).join("")}
              </div>
              <div class="detail-substats">
                ${subStats.map(([label, value]) => `<div><div class="stat-value" style="font-size: 16px;">${esc(value)}</div><div class="stat-label">${metricLabel(label)}</div></div>`).join("")}
              </div>
            </div>
            <div class="card">
              <div class="panel-head"><div><div class="panel-title">能力雷达图</div><div class="panel-subtitle">高阶数据采集后生成</div></div></div>
              <div class="radar-placeholder"><div class="radar-shape"></div><div class="panel-subtitle">待采集能力维度</div></div>
            </div>
          </div>
          <div class="detail-tabs"><span class="active">数据分析</span><span>比赛日志</span><span>荣誉记录</span><span>生涯数据</span><span>对比分析</span></div>
          <div style="margin-bottom: 16px;">${renderStaticTalent(anthro)}</div>
          <div class="card career-card"><div class="panel-head"><div><div class="panel-title">生涯数据</div><div class="panel-subtitle">按赛季汇总球员${seasonTypeLabel()}表现${careerStats ? ` · 生涯 ${fmtStat(careerStats.pts)}分 ${fmtStat(careerStats.reb)}板 ${fmtStat(careerStats.ast)}助` : ""}</div></div></div><div class="table-wrap"><table class="career-table"><thead><tr><th style="width: 92px;">赛季</th><th style="width: 72px;">球队</th><th>出场</th><th>得分</th><th>篮板</th><th>助攻</th><th>盖帽</th><th>${metricLabel("FG%")}</th><th>${metricLabel("TS%")}</th><th>${metricLabel("USG%")}</th><th>${metricLabel(advancedPrimaryLabel())}</th></tr></thead><tbody>${renderSeasonRows(statsBundle)}</tbody></table></div></div>
          <div class="detail-bottom">
            <div class="card"><div class="panel-head"><div><div class="panel-title">得分趋势</div><div class="panel-subtitle">赛季日志入库后展示折线图</div></div></div><div class="trend-placeholder">暂无比赛日志数据</div></div>
            <div class="card"><div class="panel-head"><div><div class="panel-title">荣誉与成就</div><div class="panel-subtitle">后续接入荣誉数据源</div></div></div><div class="award-list"><div class="award-item"><span class="award-icon">🏆</span><span>荣誉数据待采集</span></div><div class="award-item"><span class="award-icon">★</span><span>可先在别名/备注体系中维护重点球员</span></div></div></div>
          </div>`;
      }

      function renderTranslationNotes() {
        const form = $("playerForm");
        form.querySelectorAll(".translation-note").forEach(node => node.remove());
        if (!isZh()) return;
        const notes = {
          position: pos(form.elements.position.value),
          height: height(form.elements.height.value),
          weight: weight(form.elements.weight.value),
          country: country(form.elements.country.value),
          roster_status: roster(form.elements.roster_status.value),
        };
        for (const [field, note] of Object.entries(notes)) {
          if (!note || note === form.elements[field].value) continue;
          const node = document.createElement("div");
          node.className = "translation-note";
          node.textContent = note;
          form.elements[field].insertAdjacentElement("afterend", node);
        }
      }

      async function saveTeam() {
        const body = payload($("teamForm"));
        const saved = state.currentTeam
          ? await json(`/admin/api/teams/${state.currentTeam.nba_team_id}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
          : await json("/admin/api/teams", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
        state.teams = state.currentTeam
          ? state.teams.map(team => team.nba_team_id === saved.nba_team_id ? saved : team)
          : state.teams.concat(saved);
        if (state.section === "teamDetail" && state.currentTeam) {
          state.currentTeam = saved;
          renderTeamDetail(saved, state.currentTeamPlayers, state.currentTeamStats);
        }
        renderTeamFilters();
        renderTeams();
        closeDrawer("teamDrawer");
      }

      async function savePlayer() {
        const id = $("playerForm").elements.nba_player_id.value;
        await json(`/admin/api/players/${id}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload($("playerForm"))) });
        closeDrawer("playerDrawer");
        await loadPlayers();
      }

      let metricTooltip = null;
      function hideMetricTooltip() {
        metricTooltip?.remove();
        metricTooltip = null;
      }
      function showMetricTooltip(target) {
        const text = target.dataset.tip;
        if (!text) return;
        hideMetricTooltip();
        metricTooltip = document.createElement("div");
        metricTooltip.className = "metric-tooltip";
        metricTooltip.textContent = text;
        document.body.appendChild(metricTooltip);
        const rect = target.getBoundingClientRect();
        const tipRect = metricTooltip.getBoundingClientRect();
        const left = Math.min(window.innerWidth - tipRect.width - 12, Math.max(12, rect.left + rect.width / 2 - tipRect.width / 2));
        const top = rect.top > tipRect.height + 14 ? rect.top - tipRect.height - 10 : rect.bottom + 10;
        metricTooltip.style.left = `${left}px`;
        metricTooltip.style.top = `${top}px`;
      }

      document.querySelectorAll(".nav button").forEach(button => button.addEventListener("click", () => route(button.dataset.section)));
      document.querySelectorAll("[data-section-jump]").forEach(button => button.addEventListener("click", () => route(button.dataset.sectionJump)));
      document.querySelectorAll("[data-close]").forEach(button => button.addEventListener("click", () => closeDrawer(button.dataset.close)));
      $("themeToggleBtn").addEventListener("click", () => {
        document.body.classList.toggle("light");
        state.theme = document.body.classList.contains("light") ? "light" : "dark";
        $("themeToggleBtn").textContent = state.theme === "dark" ? "浅色主题" : "深色主题";
      });
      $("languageToggleBtn").addEventListener("click", () => {
        state.language = isZh() ? "raw" : "zh";
        $("languageToggleBtn").textContent = isZh() ? "原始视图" : "中文视图";
        renderTeamFilters();
        renderTeams();
        renderPlayers();
        if (state.section === "teamDetail" && state.currentTeam) {
          renderTeamDetail(state.currentTeam, state.currentTeamPlayers, state.currentTeamStats);
        }
        if (state.section === "playerDetail" && state.currentPlayer) {
          renderPlayerDetail(state.currentPlayer, state.currentPlayerAnthro, state.currentPlayerStats);
        }
        renderTranslationNotes();
      });
      $("globalSearch").addEventListener("input", () => {
        $("playerSearch").value = $("globalSearch").value;
        route("players");
      });
      $("sendQueryBtn").addEventListener("click", () => submitQuery());
      $("queryInput").addEventListener("keydown", event => {
        if (event.key === "Enter" && !event.shiftKey) {
          event.preventDefault();
          submitQuery();
        }
      });
      $("newQueryBtn").addEventListener("click", () => {
        state.queryMessages = [];
        renderQuery();
      });
      $("saveModelConfigBtn").addEventListener("click", () => {
        saveModelConfig().catch(error => {
          $("queryStatus").textContent = `模型配置保存失败：${error.message}`;
        });
      });
      $("query").addEventListener("click", event => {
        const questionButton = event.target.closest("[data-query-question]");
        const copyButton = event.target.closest("[data-copy-result]");
        const sqlButton = event.target.closest("[data-toggle-sql]");
        const chartButton = event.target.closest("[data-chart-placeholder]");
        if (questionButton) submitQuery(questionButton.dataset.queryQuestion);
        if (copyButton) {
          const message = state.queryMessages.find(item => item.id === copyButton.dataset.copyResult);
          if (message?.result) navigator.clipboard?.writeText(resultToTsv(message.result));
        }
        if (sqlButton) {
          const panel = $(`sql-${sqlButton.dataset.toggleSql}`);
          if (panel) panel.style.display = panel.style.display === "none" ? "block" : "none";
        }
        if (chartButton) {
          $("queryStatus").textContent = "图表生成模块已预留，后续接入可视化工作台。";
        }
      });
      const rerenderTeamsFromFirstPage = () => { state.teamPage = 1; renderTeams(); };
      const updateStatScope = async (value) => {
        state.statScope = value || "season";
        if (state.statScope === "career") state.statSeasonType = "Regular Season";
        renderStatScopeFilters();
        renderTeams();
        if (state.section === "players") await loadPlayers();
        if (state.section === "teamDetail" && state.currentTeam) await openTeamDetail(state.currentTeam.nba_team_id);
        if (state.section === "playerDetail" && state.currentPlayer) {
          const params = new URLSearchParams({ stat_scope: state.statScope, stat_season: state.statsContext.current_season, season_type: state.statSeasonType });
          state.currentPlayerStats = await json(`/admin/api/players/${state.currentPlayer.nba_player_id}/stats?${params}`);
          renderPlayerDetail(state.currentPlayer, state.currentPlayerAnthro, state.currentPlayerStats);
        }
      };
      const updateSeasonType = async (value) => {
        state.statSeasonType = value || "Regular Season";
        renderSeasonTypeToggles();
        if (state.section === "players") await loadPlayers();
        if (state.section === "teamDetail" && state.currentTeam) await openTeamDetail(state.currentTeam.nba_team_id);
        if (state.section === "playerDetail" && state.currentPlayer) {
          const params = new URLSearchParams({ stat_scope: state.statScope, stat_season: state.statsContext.current_season, season_type: state.statSeasonType });
          state.currentPlayerStats = await json(`/admin/api/players/${state.currentPlayer.nba_player_id}/stats?${params}`);
          renderPlayerDetail(state.currentPlayer, state.currentPlayerAnthro, state.currentPlayerStats);
        }
      };
      $("newTeamBtn").addEventListener("click", openNewTeam);
      $("importTeamsBtn").addEventListener("click", () => route("imports"));
      $("teamSearch").addEventListener("input", rerenderTeamsFromFirstPage);
      $("teamConference").addEventListener("change", rerenderTeamsFromFirstPage);
      $("teamDivision").addEventListener("change", rerenderTeamsFromFirstPage);
      $("teamStatusFilter").addEventListener("change", rerenderTeamsFromFirstPage);
      $("teamStatScope").addEventListener("change", event => updateStatScope(event.target.value));
      $("refreshPlayersBtn").addEventListener("click", loadPlayers);
      $("playerSearch").addEventListener("input", () => loadPlayers().catch(error => $("playerStatus").textContent = error.message));
      $("playerTeamFilter").addEventListener("change", loadPlayers);
      $("activeOnly").addEventListener("change", loadPlayers);
      $("playerStatScope").addEventListener("change", event => updateStatScope(event.target.value));
      $("detailSeasonSelect").addEventListener("change", event => updateStatScope(event.target.value));
      $("teamDetailSeasonSelect").addEventListener("change", event => updateStatScope(event.target.value));
      $("playerSeasonTypeToggle").addEventListener("click", event => {
        const button = event.target.closest("[data-season-type]");
        if (button) updateSeasonType(button.dataset.seasonType);
      });
      $("detailSeasonTypeToggle").addEventListener("click", event => {
        const button = event.target.closest("[data-season-type]");
        if (button) updateSeasonType(button.dataset.seasonType);
      });
      $("teamDetailSeasonTypeToggle").addEventListener("click", event => {
        const button = event.target.closest("[data-season-type]");
        if (button) updateSeasonType(button.dataset.seasonType);
      });
      document.addEventListener("mouseover", event => {
        const target = event.target.closest(".metric-tip");
        if (target) showMetricTooltip(target);
      });
      document.addEventListener("focusin", event => {
        const target = event.target.closest(".metric-tip");
        if (target) showMetricTooltip(target);
      });
      document.addEventListener("mouseout", event => {
        if (event.target.closest(".metric-tip")) hideMetricTooltip();
      });
      document.addEventListener("focusout", event => {
        if (event.target.closest(".metric-tip")) hideMetricTooltip();
      });
      $("refreshSyncBtn").addEventListener("click", loadSyncRuns);
      $("refreshTasksBtn").addEventListener("click", loadSyncTasks);
      $("syncTaskGrid").addEventListener("click", event => {
        const button = event.target.closest("[data-run-sync-task]");
        if (!button || button.disabled) return;
        runSyncTask(button.dataset.runSyncTask);
      });
      $("backToTeamsBtn").addEventListener("click", () => route("teams"));
      $("teamDetailCrumb").addEventListener("click", event => {
        if (event.target.id === "teamDetailBackCrumb") route("teams");
      });
      $("teamDetailContent").addEventListener("click", event => {
        const editTeam = event.target.closest("[data-edit-team]");
        const teamMembers = event.target.closest("[data-team-members]");
        const favoriteTeam = event.target.closest("[data-detail-favorite-team]");
        const viewPlayer = event.target.closest("[data-view-player]");
        if (editTeam) openTeam(editTeam.dataset.editTeam);
        if (teamMembers) {
          $("playerTeamFilter").value = teamMembers.dataset.teamMembers;
          route("players");
        }
        if (favoriteTeam) {
          const abbr = favoriteTeam.dataset.detailFavoriteTeam;
          state.teamFavorites = state.teamFavorites.includes(abbr)
            ? state.teamFavorites.filter(item => item !== abbr)
            : state.teamFavorites.concat(abbr);
          localStorage.setItem("hooplens_team_favorites", JSON.stringify(state.teamFavorites));
          renderTeamDetail(state.currentTeam, state.currentTeamPlayers, state.currentTeamStats);
          renderTeams();
        }
        if (viewPlayer) openPlayerDetail(viewPlayer.dataset.viewPlayer, "teamDetail");
      });
      $("backToPlayersBtn").addEventListener("click", () => route(state.playerBackSection === "teamDetail" ? "teamDetail" : "players"));
      $("playerDetailCrumb").addEventListener("click", event => {
        if (event.target.id === "playerDetailBackCrumb") route(state.playerBackSection === "teamDetail" ? "teamDetail" : "players");
      });
      $("teamsGrid").addEventListener("click", event => {
        const editTeam = event.target.closest("[data-edit-team]");
        const viewTeam = event.target.closest("[data-view-team]");
        const teamMembers = event.target.closest("[data-team-members]");
        const favoriteTeam = event.target.closest("[data-favorite-team]");
        const teamStats = event.target.closest("[data-team-stats]");
        const teamMore = event.target.closest("[data-team-more]");
        if (editTeam) openTeam(editTeam.dataset.editTeam);
        if (viewTeam) openTeamDetail(viewTeam.dataset.viewTeam);
        if (teamMembers) {
          $("playerTeamFilter").value = teamMembers.dataset.teamMembers;
          route("players");
        }
        if (favoriteTeam) {
          const abbr = favoriteTeam.dataset.favoriteTeam;
          state.teamFavorites = state.teamFavorites.includes(abbr)
            ? state.teamFavorites.filter(item => item !== abbr)
            : state.teamFavorites.concat(abbr);
          localStorage.setItem("hooplens_team_favorites", JSON.stringify(state.teamFavorites));
          renderTeams();
        }
        if (teamStats) {
          openTeamDetail(teamStats.dataset.teamStats);
        }
        if (teamMore) openTeam(teamMore.dataset.teamMore);
      });
      $("teamPager").addEventListener("click", event => {
        if (!event.target.dataset.teamPage) return;
        state.teamPage = Number(event.target.dataset.teamPage);
        renderTeams();
      });
      $("teamPager").addEventListener("change", event => {
        if (event.target.id === "teamPageSize") {
          state.teamPageSize = Number(event.target.value);
          state.teamPage = 1;
          renderTeams();
        }
      });
      $("teamPager").addEventListener("keydown", event => {
        if (event.target.id === "teamJumpPage" && event.key === "Enter") {
          state.teamPage = Math.max(1, Number(event.target.value) || 1);
          renderTeams();
        }
      });
      $("playersTable").addEventListener("click", event => {
        const editPlayer = event.target.closest("[data-edit-player]");
        const viewPlayer = event.target.closest("[data-view-player]");
        if (editPlayer) openPlayer(editPlayer.dataset.editPlayer);
        if (viewPlayer) openPlayerDetail(viewPlayer.dataset.viewPlayer);
      });
      $("saveTeamBtn").addEventListener("click", saveTeam);
      $("savePlayerBtn").addEventListener("click", savePlayer);
      $("playerForm").addEventListener("input", renderTranslationNotes);

      init().catch(error => {
        document.querySelector(".content").innerHTML = `<div class="card pad"><h1>后台加载失败</h1><p class="page-desc">${esc(error.message)}</p></div>`;
      });
    </script>
  </body>
</html>
"""
