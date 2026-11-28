#!/usr/bin/env python3
"""Zam Rejoin • zam2109 & anyne. Python 3.9+, standard library only."""
import argparse
import collections
import concurrent.futures
import contextlib
import hmac
import http.client
import http.server
import json
import math
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import textwrap
import threading
import time
import urllib.error
import urllib.request
import webbrowser

ZAM_ANDROID = sys.platform == "android" or Path("/system/bin/getprop").exists()
ZAM_MANAGER = "https://rejoinmanager.zam2109shop.vn/auth.php?action="
ZAM_PRESETS = {"2753915549": "Blox Fruits", "4924922222": "Brookhaven RP",
               "920587237": "Adopt Me!", "113814738390716": "Untitled Upgrade Tree"}
ZAM_DEFAULT = {"customDpi": False, "dpi": 700, "settle": 12, "grace": 75, "poll": 6, "retries": 4}
ZAM_LIMITS = {"dpi": (160, 960), "settle": (3, 90), "grace": (30, 300),
              "poll": (2, 30), "retries": (1, 10)}
ZAM_PACK = re.compile(r"[A-Za-z][\w]*(?:\.[A-Za-z][\w]*)+", re.ASCII)
ZAM_ORIGINAL = ("com.roblox.client", "com.roblox.client.vnggames")
ZAM_HTML = r'''<!doctype html>
<html lang="vi">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <title>Zam Rejoin</title>
    <link rel="icon" type="image/webp" href="data:image/webp;base64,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" />
    <style>
      * {
        box-sizing: border-box;
      }
      html {
        background: #f4f1ea;
      }
      body {
        margin: 0;
        font:
          16px/1.5 system-ui,
          -apple-system,
          Segoe UI,
          sans-serif;
        color: #222720;
      }
      button,
      input,
      select {
        font: inherit;
      }
      button {
        cursor: pointer;
      }
      button:disabled {
        opacity: 0.5;
        cursor: wait;
      }
      button:focus-visible,
      input:focus-visible,
      select:focus-visible,
      a:focus-visible {
        outline: 3px solid #ad521b;
        outline-offset: 3px;
      }
      header {
        background: #212821;
        color: #fcf9ef;
        padding: 16px max(20px, calc((100vw - 1120px) / 2));
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
      }
      .brand {
        font-size: 19px;
        font-weight: 780;
        display: flex;
        align-items: center;
        gap: 12px;
        letter-spacing: -0.6px;
      }
      .mark {
        background: #ffbd75;
        color: #20251f;
        border-radius: 7px;
        width: 34px;
        height: 34px;
        display: grid;
        place-items: center;
        font: italic 900 27px/1 Georgia;
      }
      .env {
        font:
          12px ui-monospace,
          monospace;
        color: #f3e2c8;
      }
      .env:before {
        content: "";
        display: inline-block;
        background: #f1ad67;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        margin-right: 8px;
      }
      .shell {
        max-width: 1120px;
        margin: 46px auto;
        display: grid;
        grid-template-columns: minmax(185px, 240px) minmax(0, 1fr);
        gap: clamp(24px, 5vw, 84px);
        padding: 0 22px;
      }
      aside {
        border-top: 3px solid #292e26;
        padding-top: 15px;
      }
      aside h2 {
        font-size: 14px;
        margin: 0 0 18px;
      }
      .step {
        display: flex;
        gap: 12px;
        align-items: center;
        color: #666b60;
        padding: 11px 4px;
        border-bottom: 1px solid #d4d4c7;
        font-size: 14px;
      }
      .step i {
        border: 1px solid #a4aa9c;
        width: 17px;
        height: 17px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        font: 11px monospace;
      }
      .step.sel {
        color: #222720;
        font-weight: 720;
      }
      .step.sel i {
        background: #ffbf80;
        border-color: #282d24;
        box-shadow: inset 0 0 0 3px #f6f2e9;
      }
      .step.past i {
        background: #dbe5cf;
      }
      .credit {
        font:
          12px ui-monospace,
          monospace;
        margin-top: 20px;
        color: #5d6559;
      }
      .paper {
        border: 1px solid #c8cabd;
        background: #fffdf7;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 4px 0 #e3e2d6;
      }
      .hero {
        padding: clamp(22px, 4vw, 44px);
        padding-bottom: 20px;
      }
      .eyebrow {
        font:
          700 12px/1.5 ui-monospace,
          monospace;
        letter-spacing: 0.1em;
        color: #845023;
        text-transform: uppercase;
      }
      .hero h1 {
        font-size: clamp(29px, 4.5vw, 48px);
        letter-spacing: -0.055em;
        line-height: 1.08;
        margin: 12px 0;
      }
      .hero p,
      .hint,
      small {
        color: #576153;
      }
      .hero p {
        margin: 0;
        max-width: 62ch;
      }
      .body {
        padding: 0 clamp(20px, 4vw, 44px) clamp(22px, 4vw, 40px);
      }
      .choices,
      .fields,
      .stats {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
      }
      .choice {
        position: relative;
        text-align: left;
        display: flex;
        flex-direction: column;
        gap: 6px;
        align-items: start;
        border: 1px solid #bec4b6;
        background: #faf9f2;
        border-radius: 10px;
        padding: 19px;
        min-height: 110px;
        color: inherit;
      }
      .choice:hover,
      .choice.on {
        background: #fbedd8;
        border-color: #9d6237;
      }
      .choice b {
        font-size: 21px;
        letter-spacing: -0.04em;
      }
      .choice span {
        font-size: 14px;
        color: #485041;
      }
      .choice .arrow {
        align-self: flex-end;
        line-height: 1;
        color: #854b22;
        font-size: 22px;
      }
      .bar {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
        margin-top: 22px;
      }
      .btn {
        background: #f9f8ef;
        border: 1px solid #b9c0b2;
        color: #293126;
        padding: 10px 16px;
        border-radius: 7px;
        font-weight: 650;
      }
      .primary {
        background: #243023;
        border-color: #243023;
        color: white;
      }
      .danger {
        color: #8b372a;
        background: #fff0e9;
        border-color: #d9af9c;
      }
      [aria-busy="true"] {
        cursor: progress;
      }
      [aria-busy="true"] button {
        pointer-events: none;
        opacity: 0.65;
      }
      .btn:hover {
        filter: brightness(0.95);
      }
      label {
        display: block;
        font-size: 14px;
        font-weight: 650;
        margin: 10px 0;
      }
      input:not([type="checkbox"]),
      select {
        display: block;
        margin-top: 5px;
        width: 100%;
        min-width: 0;
        padding: 10px 12px;
        background: white;
        color: #262d23;
        border: 1px solid #aab5a5;
        border-radius: 6px;
      }
      small {
        display: block;
        font-size: 13px;
        font-weight: 400;
      }
      .pkg,
      .tab {
        padding: 12px 0;
        border-bottom: 1px solid #d6dbd0;
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        overflow-wrap: anywhere;
      }
      .pkg input {
        width: 18px;
        height: 18px;
        accent-color: #345032;
      }
      .pkg code,
      .tab code {
        overflow-wrap: anywhere;
      }
      .hint {
        font-size: 14px;
        margin: 12px 0;
      }
      .msg {
        border-left: 3px solid #be782e;
        background: #fcf1dd;
        padding: 10px 14px;
        margin: 0 0 15px;
        overflow-wrap: anywhere;
      }
      .stats {
        grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
        margin: 12px 0;
      }
      .stat {
        border: 1px solid #cdd3c4;
        border-radius: 6px;
        padding: 11px;
      }
      .stat b {
        display: block;
        font:
          700 23px ui-monospace,
          monospace;
      }
      .stat small {
        margin-bottom: 4px;
      }
      .tab {
        flex-wrap: wrap;
        justify-content: space-between;
      }
      .tag {
        border-radius: 20px;
        background: #ede9db;
        padding: 4px 9px;
        font-size: 12px;
      }
      .tag.ok {
        background: #dbead4;
        color: #244a27;
      }
      .tab .bar {
        margin: 0;
      }
      .mini {
        font-size: 12px;
        padding: 6px 8px;
      }
      .events {
        max-height: 215px;
        overflow: auto;
        margin: 8px 0;
        font:
          13px/1.8 ui-monospace,
          monospace;
        overflow-wrap: anywhere;
      }
      .events time {
        color: #697561;
      }
      .place {
        background: #f1f2e8;
        border: 1px solid #c7cfbc;
        padding: 14px;
        display: flex;
        gap: 14px;
        align-items: center;
        margin: 16px 0;
        border-radius: 8px;
      }
      .place img {
        width: 64px;
        height: 64px;
        border-radius: 7px;
      }
      .num {
        font:
          700 13px ui-monospace,
          monospace;
        color: #825327;
      }
      footer {
        display: flex;
        gap: 18px;
        padding: 18px 0;
        color: #53604f;
        font-size: 13px;
      }
      a {
        color: inherit;
      }
      h3 {
        margin: 21px 0 8px;
        font-size: 16px;
      }
      details {
        margin: 14px 0;
      }
      summary {
        cursor: pointer;
        font-weight: 650;
      }
      .off {
        display: none !important;
      }
      @media (max-width: 720px) {
        .shell {
          display: block;
          margin: 20px auto;
          padding: 0 14px;
        }
        aside {
          border: 0;
          padding: 0;
          margin-bottom: 14px;
        }
        aside h2,
        aside .credit {
          display: none;
        }
        #steps {
          display: flex;
          gap: 4px;
        }
        .step {
          padding: 0;
          border: 0;
          flex: 1;
          font-size: 0;
          height: 5px;
          background: #d3d8ca;
          border-radius: 3px;
        }
        .step i {
          display: none;
        }
        .step.sel {
          background: #aa622e;
        }
        .step.past {
          background: #616f57;
        }
        .hero {
          padding-top: 24px;
        }
        .env {
          font-size: 11px;
        }
      }
      @media (max-width: 420px) {
        .choices,
        .fields {
          grid-template-columns: 1fr;
        }
        .choice {
          min-height: auto;
        }
        .choice .arrow {
          position: absolute;
          right: 15px;
          top: 15px;
        }
        .choice span {
          padding-right: 12px;
        }
        .hero,
        .body {
          padding-left: 16px;
          padding-right: 16px;
        }
        .bar .btn {
          flex-grow: 1;
        }
      }

/* The chrome uses ink and brushed silver from the supplied crest. */
html { background:#17191d }
body { min-height:100vh; color:#20232a; background:radial-gradient(ellipse at 80% 0,#303238,transparent 57%),#17191d }
header { min-height:78px; background:#151619; border-bottom:1px solid #404147; padding-block:13px }
.brand { font:600 26px/1.1 Georgia,"Times New Roman",serif; letter-spacing:-1px }
.brand img { width:48px; height:48px; border-radius:50%; border:1px solid #9e9c98; object-fit:cover }
.env { border:1px solid #505155; color:#e2e1da; border-radius:99px; padding:6px 11px }
.env:before { background:#d6ba80 }
aside { border-color:#686666; color:#f4f0e8 }
.step,.credit,footer { color:#babbc0 }
.step { border-color:#393b41 }
.step.sel { color:#ffdfa1 }
.step.sel i { border-color:#e5cb92; background:#e2c683; box-shadow:inset 0 0 0 3px #292a2d }
.step.past i { background:#d0c4a9; color:#282826 }
.paper { background:#faf8f3; border:1px solid #b9b5ae; border-radius:18px; box-shadow:0 18px 45px #08090b38 }
.hero { position:relative; isolation:isolate; background:linear-gradient(116deg,#e6e3da,#f8f6f0 58%,#d3d0c8); border-bottom:1px solid #d2cec4; overflow:hidden; padding-block:clamp(25px,4vw,44px) }
.hero:after { content:""; position:absolute; z-index:-1; inset:0; background:repeating-linear-gradient(120deg,transparent 0 23px,#fff5 24px,transparent 25px 48px); mask-image:linear-gradient(90deg,transparent 60%,#000); pointer-events:none }
.hero h1 { font:500 clamp(33px,4.5vw,56px)/1.08 Georgia,"Times New Roman",serif; letter-spacing:-.045em; max-width:21ch }
.hero p { max-width:54ch; color:#55565b }
.eyebrow,.num { color:#775624 }
.body { padding-top:clamp(18px,3vw,32px) }
.choice { min-height:126px; border-color:#c6c3bb; background:linear-gradient(140deg,#fffefa,#f0eee7); box-shadow:0 2px 5px #25232309; transition:transform .18s,box-shadow .18s,border-color .18s }
.choice b { font-family:Georgia,"Times New Roman",serif; font-size:24px }
.choice span { color:#57585c }
.choice .arrow { color:#82643a }
.choice:hover,.choice.on { background:#fffaf0; border-color:#998156; box-shadow:0 4px 14px #58482016 }
@media(hover:hover){.choice:hover {transform:translateY(-2px)}}
.btn { transition:background-color .18s,transform .18s; border-color:#b7b7b2 }
.btn:active,.choice:active {transform:translateY(1px)}
.primary { background:#27282c; border-color:#27282c }
.stat { background:white; border-color:#d2cec4 }
.stat b { font-variant-numeric:tabular-nums }
.tab,.pkg { border-color:#dad7cf }
.events { background:#eeece6; border:1px solid #dad7cf; border-radius:8px; padding:10px }
#pending:not(.off):before { content:""; display:inline-block; height:.75em; width:.75em; border:2px solid #c7bb9d; border-right-color:#584721; border-radius:50%; margin-right:.65em; animation:zam-spin .8s linear infinite }
@keyframes zam-spin {to{transform:rotate(360deg)}}
@media(max-width:720px){header{min-height:66px}.brand{font-size:23px}.brand img{height:38px;width:38px}.step{background:#424449}.step.sel{background:#e1c58e}.step.past{background:#a09c94}.paper{border-radius:13px}}
@media(max-width:420px){.choice{min-height:auto}.env{padding:5px 8px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}


      html,body{background:#101720;color:#202a38}
      header{background:#151e2a;border-bottom:1px solid #334256;flex-wrap:wrap}
      .brand,.hero h1,.choice b{font-family:system-ui,sans-serif;font-weight:720;letter-spacing:-.035em}
      .brandlinks{display:flex;align-items:center;gap:14px;flex-wrap:wrap;color:#cbd7e8;font-size:14px}
      .brandlinks a{color:#f5f8ff;text-decoration:none;font-weight:700;background:#364a76;border:1px solid #677db3;border-radius:7px;padding:6px 12px}
      .env:before,.step.sel i{background:#99b5ff}.step.sel{color:#bad0ff}
      .paper{border-color:#515f72;background:#f9fbff}.hero{background:#e8eef8;border-color:#c4cfdf}.hero:after{display:none}
      .eyebrow,.num{color:#385584}.hero h1{font-size:clamp(29px,4vw,44px)}
      .choice{background:#fff;border-color:#bdc9da}.choice:hover,.choice.on{background:#edf3ff;border-color:#7995c2}
      .choices:has(button:nth-child(3)){grid-template-columns:repeat(auto-fit,minmax(min(170px,100%),1fr))}
      details,.hook,.shortcut{padding:14px;border:1px solid #cbd4e2;border-radius:9px;background:white;margin:12px 0}
      details>summary{color:#334966}details .fields{column-gap:24px}.primary{background:#354f85;color:white;border-color:#354f85}
      .shortcut .bar{margin-top:9px}.hook small{margin:3px 0 7px}.step{border-color:#364356}
      @media(max-width:720px){.step.sel{background:#94adfc}.brandlinks{gap:8px;font-size:12px}.brandlinks .env{display:none}}
      @media(max-width:440px){header{gap:8px}.brandlinks span{font-size:11px}.brand{font-size:20px;gap:6px}.brand img{width:32px;height:32px}}
    </style>
  </head>
  <body>
    <header>
      <div class="brand"><img src="data:image/webp;base64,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" alt="" width="48" height="48"> Zam Rejoin</div>
      <div class="brandlinks"><span>zam2109 × anyne</span><a href="https://zam2109shop.vn/" target="_blank" rel="noreferrer">Zam Shop ↗</a><div id="env" class="env">Local</div></div>
    </header>
    <div class="shell">
      <aside>
        <h2 id="nav"></h2>
        <div id="steps"></div>
        <div class="credit">zam2109 × anyne</div>
      </aside>
      <main>
        <article class="paper">
          <div class="hero">
            <div class="eyebrow" id="over"></div>
            <h1 id="title"></h1>
            <p id="desc"></p>
          </div>
          <div class="body">
            <div id="msg" class="msg off" role="status"></div>
            <div id="pending" role="status" class="hint off"></div>
            <div id="content"></div>
          </div>
        </article>
        <footer>
          <span>zam2109 × anyne</span
          ><a href="https://discord.gg/EbxdTtEvht" target="_blank" rel="noreferrer">Discord</a
          ><a href="https://zam2109shop.vn/" target="_blank" rel="noreferrer">Shop</a>
        </footer>
      </main>
    </div>
    <script>
      "use strict";
      const $ = (id) => document.getElementById(id),
        esc = (v) =>
          String(v ?? "").replace(
            /[&<>"']/g,
            (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
          );
      const token = location.hash.slice(1) || sessionStorage.getItem("zamToken") || "";
      if (location.hash) {
        sessionStorage.setItem("zamToken", token);
        history.replaceState({}, "", "/");
      }
      let lang = sessionStorage.getItem("zamLang") || "vi",
        step = 0,
        advanced = false,
        busy = false,
        snapshot = null,
        filter = "",
        packs = [],
        selected = new Set(),
        place = null,
        placeInput = "2753915549",
        scanDone = false,
        loginOpen = false,
        loginKind = "password",
        verified = false,
        lastError = "",
        timer = null,
        expanded = false;
      const presets = {"2753915549": "Blox Fruits", "4924922222": "Brookhaven RP", "920587237": "Adopt Me!", "113814738390716": "Untitled Upgrade Tree"},
        defaults = {"customDpi": false, "dpi": 700, "settle": 12, "grace": 75, "poll": 6, "retries": 4},
        opts = { ...defaults };
      let hookUrl = "", accountPanel = false;
      const t = (vi, en) => (lang === "vi" ? vi : en);
      const overrides = {};
      const stages = () => [
        t("Ngôn ngữ", "Language"),
        t("Tài khoản", "Account"),
        t("Chế độ", "Mode"),
        t("Ứng dụng", "Apps"),
        "Place",
        t("Theo dõi", "Monitor"),
      ];
      const titles = () => [
        t("Chọn ngôn ngữ", "Choose your language"),
        t("Kết nối Zam Manager?", "Connect to Zam Manager?"),
        t("Bạn muốn chạy thế nào?", "How would you like to run?"),
        t("Xác nhận ứng dụng Roblox", "Confirm your Roblox apps"),
        t("Chọn Place để vào", "Choose a Place"),
        t("Phiên rejoin", "Rejoin session"),
      ];
      const desc = () => [
        t(
          "Chọn ngôn ngữ cho hướng dẫn, cài đặt và trạng thái của từng tab.",
          "Choose the language for setup, settings and tab status.",
        ),
        t(
          "Đăng nhập để kiểm tra tài khoản của bạn. Bạn cũng có thể dùng rejoin ở chế độ khách.",
          "Sign in to verify your account, or continue rejoining as a guest.",
        ),
        t(
          "Cả hai chế độ đều cho bạn xem lại ứng dụng và Place trước khi chạy.",
          "Both modes let you review apps and the Place before launch.",
        ),
        t(
          "Chỉ đánh dấu các bản Roblox bạn muốn mở. Tab sẽ mở theo thứ tự trong danh sách.",
          "Select the Roblox installations to launch. Tabs open in the order shown.",
        ),
        t(
          "Chọn nhanh một game hoặc nhập Place ID. Kiểm tra kết quả trước khi bắt đầu.",
          "Choose a game or enter a Place ID. Review the result before starting.",
        ),
        t(
          "Theo dõi từng tab. Bạn có thể quay lại trang này trong khi tool chạy.",
          "Monitor individual tabs. You can return to this page while the tool runs.",
        ),
      ];
      const messages = {
        badHook: ["Link webhook chưa đúng. Sao chép URL trong Discord → Tích hợp → Webhook.", "Copy a webhook URL from Discord → Integrations → Webhooks."],
        hookSent: ["Đã gửi báo cáo Discord", "Discord report sent"], hookFailed: ["Gửi Discord thất bại. Tool sẽ thử lại ở kỳ sau.", "Discord report failed. The next report is due in five minutes."],
        accountOpened: ["Đã mở Roblox. Đăng nhập trong ứng dụng rồi quay lại đây.", "Roblox opened. Sign in there, then come back."],
        accountPreview: ["Trên điện thoại, nút này mở đúng bản Roblox đã chọn.", "On Android, this opens the selected Roblox app."],
        noSavedDpi: ["Chưa có DPI cũ được lưu trên máy.", "No previous density is saved."],
        dpiRestored: ["Đã đặt lại DPI đã lưu.", "Previous density restored."],
        shortcutPreview: ["Trên Android, lối tắt sẽ có trong Termux:Widget.", "On Android the shortcut appears in Termux:Widget."],
        shortcutSaved: ["Đã tạo lối tắt. Trên màn hình chính, thêm tiện ích Termux:Widget rồi chọn Zam Rejoin. Nếu chưa có tiện ích, cài Termux:Widget từ cùng nguồn với Termux.", "Shortcut saved. Add Termux:Widget to your home screen and choose Zam Rejoin. If needed, install the widget from the same source as Termux."],
        shortcutConflict: ["Đã có lối tắt khác tên Zam Rejoin. Hãy đổi tên lối tắt đó rồi thử lại.", "A different shortcut uses this name. Rename it and try again."],
        installFirst: ["Chạy bước cài đặt để tạo lệnh zam trước.", "Run the installer to set up the zam command first."],
        idle: ["Sẵn sàng", "Ready"],
        running: ["Đang chạy", "Running"],
        stopping: ["Đang dừng", "Stopping"],
        stopped: ["Đã dừng", "Stopped"],
        queued: ["Chờ đến lượt", "Queued"],
        joining: ["Đang mở game", "Joining"],
        stabilizing: ["Đã kết nối · chờ ổn định", "Connected · settling"],
        online: ["Đã vào game", "In game"],
        hopping: ["Đang chuyển server", "Teleporting"],
        observing: ["Chờ kết nối phục hồi", "Waiting for recovery"],
        cooldown: ["Chờ thử lại", "Retry delay"],
        uncertain: ["Cần xác nhận đã vào game", "Confirm game entry"],
        skipped: ["Bỏ qua tab", "Skipped"],
        attention: ["Cần kiểm tra tab", "Check this tab"],
        launchError: ["Không mở được tab", "Launch failed"],
        tileError: ["ROM chưa xếp được cửa sổ này", "Window placement unavailable on this ROM"],
        probeError: ["Chưa đọc được trạng thái Android", "Android status unavailable"],
        deviceError: [
          "Lệnh Android thất bại. Kiểm tra quyền su của Termux.",
          "Android command failed. Check the root permission for Termux.",
        ],
        rootError: [
          "Cần cấp quyền root cho Termux rồi quét lại.",
          "Grant Termux root access and scan again.",
        ],
        densityError: ["Không xác nhận được DPI của thiết bị.", "Could not verify the device density."],
        restoreError: [
          "Chưa khôi phục được DPI. Mở lại tool sau khi cấp quyền root.",
          "DPI restoration failed. Reopen the tool with root access.",
        ],
        busy: [
          "Phiên đang chạy. Hãy đợi hoặc dừng phiên trước.",
          "A session is active. Wait or stop it first.",
        ],
        selectApps: ["Hãy chọn ít nhất một ứng dụng đã quét.", "Select at least one scanned app."],
        invalidSettings: ["Kiểm tra lại giá trị cài đặt.", "Check the settings and try again."],
        invalidPlace: [
          "Nhập Place ID hợp lệ và kiểm tra lại.",
          "Enter a valid Place ID and check again.",
        ],
        placeUnavailable: [
          "Chưa xác minh được Place. Kiểm tra ID và kết nối Roblox.",
          "Could not verify this Place. Check the ID and Roblox connectivity.",
        ],
        invalidAccount: [
          "Tài khoản hoặc API key chưa được xác thực.",
          "Unable to verify this account or API key.",
        ],
        serviceError: [
          "Không kết nối được dịch vụ. Hãy thử lại.",
          "Service unavailable. Please retry.",
        ],
        noAccess: [
          "Mở liên kết đầy đủ được in trong Termux để điều khiển phiên.",
          "Open the full link printed in the terminal to control this session.",
        ],
        offline: [
          "Mất kết nối. Mở Termux và gõ zam để quay lại bảng điều khiển.",
          "Disconnected. Open Termux and run zam to return to the dashboard.",
        ],
        closed: ["Đã tắt tool. Bạn có thể đóng trang này.", "Tool shut down. You can close this page."],
      };
      const m = (k) => (messages[k] ? t(...messages[k]) : k);
      const btn = (a, label, style = "", attrs = "") =>
        '<button type="button" class="btn ' +
        style +
        '" data-act="' +
        a +
        '" ' +
        attrs +
        ">" +
        esc(label) +
        "</button>";
      const choice = (a, title, note) =>
        '<button class="choice" data-act="' +
        a +
        '"><i class="arrow" aria-hidden="true">↗</i><b>' +
        esc(title) +
        "</b><span>" +
        esc(note) +
        "</span></button>";
      const back = () => btn("back", t("← Quay lại", "← Back"));
      const section = (str) => '<div class="bar">' + str + "</div>";
      const note = (str) => '<p class="hint">' + esc(str) + "</p>";
      const zamOriginal = ["com.roblox.client", "com.roblox.client.vnggames"];
      const fields = {
        dpi: [
          "DPI thiết bị",
          "Device DPI",
          "Đổi mật độ toàn máy nếu chỉ chạy clone. Nếu chữ quá lớn hoặc Android báo kích thước không phù hợp, dùng DPI của máy.",
          "Changes device density for clone-only sessions. Keep device density if Android shows a display-size warning.",
          160,
          960,
        ],
        settle: [
          "Chờ ổn định (giây)",
          "Settle time (sec)",
          "Thời gian kết nối phải ổn định trước khi mở tab kế.",
          "Time to wait after connection before opening the next tab.",
          3,
          90,
        ],
        grace: [
          "Chờ phục hồi (giây)",
          "Recovery window (sec)",
          "Đợi chuyển server hoặc phục hồi kết nối trước khi thử lại.",
          "Time allowed for teleports and recovery before retrying.",
          30,
          300,
        ],
        poll: [
          "Chu kỳ kiểm tra (giây)",
          "Check interval (sec)",
          "Khoảng cách giữa hai vòng kiểm tra.",
          "Time between monitoring passes.",
          2,
          30,
        ],
        retries: [
          "Số lần thử lại mỗi tab",
          "Retries per tab",
          "Khi hết lượt, tool chờ bạn kiểm tra tab.",
          "After the limit the tab waits for your review.",
          1,
          10,
        ],
      };
      function zamSettings() {
        let density = "", recovery = "";
        for (const [k, f] of Object.entries(fields)) {
          const input =
            "<label>" +
            t(f[0], f[1]) +
            '<input data-opt="' +
            k +
            '" type="number" min="' +
            f[4] +
            '" max="' +
            f[5] +
            '" value="' +
            (opts[k] ?? "") +
            '"><small>' +
            t(f[2], f[3]) +
            "</small></label>";
          if (k === "dpi") density = input;
          else recovery += input;
        }
        return '<label><input type="checkbox" data-opt="customDpi" '+(opts.customDpi?'checked':'')+'> '+t("Tự đặt DPI cho phiên clone","Set a custom DPI for clones")+'</label><div id="customDensity" '+(opts.customDpi?'':'hidden')+'>'+density+'</div>' + btn("restore",t("Khôi phục DPI trước đây","Restore previous density"),"mini") +
          '<details><summary>'+t("Thời gian chờ và số lần thử lại","Timing and retries")+'</summary><div class="fields">'+recovery+'</div></details>';
      }
      function zamHookField() {
        return '<label class="hook">Discord webhook <small>'+t("Tùy chọn · Báo số tab, RAM, CPU và thời gian chạy mỗi 5 phút.","Optional · Send tab count, RAM, CPU and uptime every five minutes.")+'</small><input type="password" id="hook" autocomplete="off" spellcheck="false" placeholder="https://discord.com/api/webhooks/…" value="'+esc(hookUrl)+'"></label>';
      }
      function zamAccounts() {
        return '<h3>'+t("Đăng nhập Roblox","Sign in to Roblox")+'</h3>'+note(t("Chọn bản Roblox cần mở. Trong game, dùng tên đăng nhập hoặc Đăng nhập nhanh từ thiết bị đã đăng nhập.","Pick an installation. In Roblox, sign in normally or use Quick Login from a device already signed in."))+
          packs.map(pkg=>'<div class="tab"><code>'+esc(pkg)+'</code>'+btn("openAccount",t("Mở Roblox","Open Roblox"),"mini",'data-target="'+esc(pkg)+'"')+'</div>').join("")+
          (!packs.length?note(t("Chưa tìm thấy bản Roblox nào.","No Roblox installation found.")):"")+section(btn("scan",t("Quét lại","Rescan"))+btn("accountBack",t("Quay lại","Back")));
      }
      function zamPacks() {
        const list = packs.filter((p) => p.toLowerCase().includes(filter.toLowerCase()));
        return (
          '<div class="num">' +
          t("Tìm thấy", "Found") +
          " " +
          packs.length +
          " · " +
          t("Đang chọn", "Selected") +
          " " +
          selected.size +
          "</div>" +
          list
            .map(
              (p) =>
                '<label class="pkg"><input type="checkbox" data-pkg="' +
                esc(p) +
                '" ' +
                (selected.has(p) ? "checked" : "") +
                "><code>" +
                esc(p) +
                "</code></label>",
            )
            .join("") +
          (!list.length
            ? note(
                scanDone
                  ? t(
                      "Chưa có ứng dụng phù hợp. Hãy kiểm tra bản cài Roblox hoặc đổi từ lọc rồi quét lại.",
                      "No matches. Check the installed Roblox apps or change the filter and rescan.",
                    )
                  : t("Đang chuẩn bị danh sách…", "Preparing the list…"),
              )
            : "")
        );
      }
      function zamOverrides() {
        if (!advanced) return "";
        const rows = [...selected]
          .map((pkg) => {
            const value = overrides[pkg];
            const placeholder = t("Mặc định · Place chung", "Default · shared Place");
            return (
              "<label><code>" +
              esc(pkg) +
              '</code><input inputmode="numeric" maxlength="19" data-custom="' +
              esc(pkg) +
              '" value="' +
              esc(value?.id || "") +
              '" placeholder="' +
              placeholder +
              '"><small>' +
              esc(value?.name || placeholder) +
              "</small></label>"
            );
          })
          .join("");
        return (
          '<details id="overrides"><summary>' +
          t("Place riêng cho từng tab", "Per-tab Places") +
          "</summary>" +
          note(
            t(
              "Để trống để dùng Place chung. Bấm kiểm tra để xác minh tất cả ID.",
              "Leave blank for the shared Place. Check Places to verify all IDs.",
            ),
          ) +
          rows +
          "</details>"
        );
      }
      function zamSetup() {
        if (step === 0)
          return (
            '<div class="choices">' +
            choice("vi", "Tiếng Việt", "Dùng giao diện tiếng Việt") +
            choice("en", "English", "Use the English interface") +
            "</div>"
          );
        if (step === 1) {
          let form = "";
          if (loginOpen) {
            form =
              '<form id="loginForm"><label>' +
              t("Cách xác thực", "Sign-in method") +
              '<select id="method"><option value="password">' +
              t("Tên đăng nhập và mật khẩu", "Username and password") +
              '</option><option value="key" ' +
              (loginKind === "key" ? "selected" : "") +
              ">API key</option></select></label>" +
              (loginKind === "key"
                ? '<label>API key<input id="key" type="password" autocomplete="off" required></label>'
                : "<label>" +
                  t("Tên đăng nhập", "Username") +
                  '<input id="user" autocomplete="username" required></label><label>' +
                  t("Mật khẩu", "Password") +
                  '<input id="pw" type="password" autocomplete="current-password" required></label>') +
              note(
                t(
                  "Thông tin xác thực chỉ gửi đến rejoinmanager.zam2109shop.vn để kiểm tra tài khoản.",
                  "Credentials are sent only to rejoinmanager.zam2109shop.vn for account verification.",
                ),
              ) +
              '<button class="btn primary" type="submit">' +
              t("Xác thực", "Verify account") +
              "</button></form>";
          }
          return (
            form +
            section(
              (!loginOpen ? btn("login", t("Đăng nhập", "Sign in"), "primary") : "") +
                btn("guest", t("Bỏ qua", "Skip")) +
                back(),
            )
          );
        }
        if (step === 2 && accountPanel) return zamAccounts();
        if (step === 2)
          return (
            (verified
              ? note(t("Đã xác thực tài khoản Zam Manager.", "Zam Manager account verified."))
              : "") +
            '<div class="choices">' +
            choice(
              "basic",
              t("Đơn giản", "Simple"),
              t(
                "Chọn ứng dụng và Place. Roblox và clone mở theo cài đặt hiển thị của máy.",
                "Choose apps and a Place. Roblox and clones use the device display settings.",
              ),
            ) +
            choice(
              "advanced",
              t("Nâng cao", "Advanced"),
              t(
                "Chỉnh DPI, thời gian chờ, số lần thử lại hoặc Place riêng cho mỗi tab.",
                "Set density, recovery timing, retry limits and per-tab Places.",
              ),
            ) +
            choice("accounts",t("Tài khoản Roblox","Roblox accounts"),t("Chọn ứng dụng để đăng nhập hoặc đổi tài khoản.","Open an installation to sign in or switch account.")) +
            "</div>" +
            section(back())
          );
        if (step === 3)
          return (
            (advanced
              ? "<details " +
                (expanded ? "open" : "") +
                ' id="settings"><summary>' +
                t("Cài đặt nâng cao", "Advanced settings") +
                "</summary>" +
                zamSettings() +
                "</details>"
              : "") +
            "<label>" +
            t("Lọc tên package", "Filter package name") +
            '<input id="filter" value="' +
            esc(filter) +
            '" placeholder="com, vip, anya…" autocomplete="off"></label><div id="packlist">' +
            zamPacks() +
            "</div>" +
            section(
              btn("confirmPacks", t("Xác nhận danh sách", "Confirm selection"), "primary") +
                btn("scan", t("Quét và chọn lại", "Rescan and reselect")) +
                back(),
            )
          );
        if (step === 4) {
          const options = Object.entries(presets)
            .map(
              ([id, n]) =>
                '<option value="' +
                id +
                '" ' +
                (id === placeInput ? "selected" : "") +
                ">" +
                esc(n) +
                "</option>",
            )
            .join("");
          return (
            "<label>" +
            t("Place có sẵn", "Preset Place") +
            '<select id="preset"><option value="">' +
            t("Nhập ID riêng", "Custom Place ID") +
            "</option>" +
            options +
            '</select></label><label>Place ID<input id="placeId" inputmode="numeric" value="' +
            esc(placeInput) +
            '" maxlength="19"></label>' +
            zamOverrides() +
            btn("lookup", t("Kiểm tra Place", "Check Place")) +
            (place
              ? '<div class="place">' +
                (place.image ? '<img alt="" src="' + esc(place.image) + '">' : "") +
                "<div><strong>" +
                esc(place.name) +
                "</strong><small>Place ID " +
                esc(place.id) +
                " · " +
                (place.source === "catalog"
                  ? t("Danh mục cài sẵn", "Built-in catalog")
                  : place.source === "place"
                    ? t("Tên Place từ Roblox", "Place name from Roblox")
                    : t("Tên trải nghiệm từ Roblox", "Experience name from Roblox")) +
                "</small></div></div>"
              : "") +
            note(
              selected.size +
                " " +
                t("tab đã chọn", "selected tabs") +
                " · " +
                (!advanced || !opts.customDpi || [...selected].some(pkg => zamOriginal.includes(pkg))
                  ? t("Giữ DPI hiện tại", "Keep current density")
                  : (advanced ? opts.dpi : 700) + " DPI"),
            ) +
            zamHookField() +
            section(
              btn(
                "start",
                t("Bắt đầu rejoin", "Start rejoining"),
                "primary",
                !place ? "disabled" : "",
              ) + back(),
            )
          );
        }
        return zamMonitor();
      }
      function zamMonitor() {
        const s = snapshot;
        if (!s) return "";
        const live = s.phase === "running",
          counter = s.rows.filter((r) => r.launched).length,
          seconds = s.elapsed;
        const stats = [
          [t("Tab đã khởi động", "Tabs launched"), counter + " / " + s.rows.length],
          ["RAM", s.ram === null ? "—" : s.ram + " GiB"],
          ["CPU", s.cpu === null ? "—" : s.cpu + "%"],
          [
            t("Thời gian chạy", "Elapsed"),
            [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
              .map((n) => String(n).padStart(2, "0"))
              .join(":"),
          ],
        ];
        let html =
          '<div class="num">' +
          m(s.phase) +
          '</div><div class="stats">' +
          stats
            .map((x) => '<div class="stat"><small>' + x[0] + "</small><b>" + x[1] + "</b></div>")
            .join("") +
          "</div>";
        if (!s.shortcut) html += '<div class="shortcut"><strong>'+t("Thêm lối tắt để mở Zam Rejoin?","Add a shortcut to open Zam Rejoin?")+'</strong>'+section(btn("shortcutYes",t("Có, thêm lối tắt","Add shortcut"),"primary")+btn("shortcutNo",t("Không","No")))+'</div>';
        else if (s.shortcut !== "declined") html += note(m(s.shortcut));
        if (s.preview)
          html += note(
            t(
              "Mô phỏng trên PC dùng thời gian rút ngắn. RAM và CPU chỉ đo trên Android.",
              "PC preview uses accelerated timing. RAM and CPU are measured on Android.",
            ),
          );
        html += s.rows
          .map((r, i) => {
            const attr = 'data-target="' + esc(r.pkg) + '"';
            let controls = "";
            if (live) {
              if (["uncertain", "joining", "stabilizing"].includes(r.status))
                controls += btn("confirm", t("Đã thấy vào game", "Confirm in game"), "mini", attr);
              if (["attention", "launchError", "skipped", "uncertain"].includes(r.status))
                controls += btn("retry", t("Thử lại", "Retry"), "mini", attr);
              if (!["online", "skipped", "queued"].includes(r.status))
                controls += btn("skip", t("Bỏ qua tab", "Skip tab"), "mini", attr);
              if (s.preview && r.status === "online")
                controls +=
                  btn("hop", t("Thử hop", "Test hop"), "mini", attr) +
                  btn("dead", t("Thử mất tab", "Test closed tab"), "mini", attr);
            }
            return (
              '<div class="tab"><div><small>Tab ' +
              (i + 1) +
              " · " +
              t("Lượt mở", "Launches") +
              " " +
              r.attempts +
              " · Place " +
              esc(r.place) +
              "</small><code>" +
              esc(r.pkg) +
              '</code></div><span class="tag ' +
              (r.status === "online" ? "ok" : "") +
              '">' +
              m(r.status) +
              "</span>" +
              (controls ? section(controls) : "") +
              "</div>"
            );
          })
          .join("");
        html += section(
          (live ? btn("stop", t("Dừng rejoin", "Stop rejoining"), "danger") : "") +
            (s.phase === "stopped" ? btn("again", t("Thiết lập lại", "New session")) : "") +
            btn("exit", t("Tắt tool", "Shut down tool"), "danger"),
        );
        return (
          html +
          "<h3>" +
          t("Nhật ký phiên", "Session log") +
          '</h3><div class="events">' +
          s.events
            .map(
              (e) =>
                "<div><time>" +
                new Date(e[0] * 1000).toLocaleTimeString(lang) +
                "</time> " +
                esc(m(e[1])) +
                " " +
                esc(e[2]) +
                "</div>",
            )
            .join("") +
          "</div>"
        );
      }
      function zamMsg(key) {
        lastError = key;
        $("msg").textContent = key ? m(key) : "";
        $("msg").classList.toggle("off", !key);
      }
      let zamLastStep = -1;
      function zamDraw() {
        document.documentElement.lang = lang;
        $("env").textContent = snapshot?.preview
          ? t("Xem thử trên PC", "PC preview")
          : "Local · Android";
        $("nav").textContent = t("Thiết lập phiên", "Session setup");
        $("steps").innerHTML = stages()
          .map(
            (v, i) =>
              '<div class="step ' +
              (i === step ? "sel" : i < step ? "past" : "") +
              '"><i>' +
              (i < step ? "✓" : "") +
              "</i>" +
              v +
              "</div>",
          )
          .join("");
        $("over").textContent = String(step + 1).padStart(2, "0") + " / 06   ·   " + stages()[step];
        $("title").textContent = titles()[step];
        $("desc").textContent = desc()[step];
        $("content").innerHTML = zamSetup();
        if (step !== zamLastStep && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
          document.querySelector(".hero").animate?.([{opacity: .6}, {opacity: 1}], {duration: 200});
          $("content").animate?.([{opacity: .25, transform: "translateY(6px)"}, {opacity: 1, transform: "translateY(0)"}], {duration: 240, easing: "ease-out"});
        }
        zamLastStep = step;
        zamMsg(lastError);
      }
      async function zamApi(kind, data = {}) {
        let r;
        try {
          r = await fetch("/api/" + kind, {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-Zam-Session": token },
            body: JSON.stringify(data),
          });
        } catch {
          throw Error("offline");
        }
        let out = await r.json();
        if (!r.ok) throw Error(out.error || "offline");
        return out;
      }
      async function zamScan() {
        packs = (await zamApi("scan")).packages;
        selected = new Set(packs.filter((p) => p.toLowerCase().includes(filter.toLowerCase())));
        scanDone = true;
      }
      function zamValid() {
        return Object.entries(fields).every(
          ([k, f]) => Number.isInteger(opts[k]) && opts[k] >= f[4] && opts[k] <= f[5],
        );
      }
      async function zamDo(a, target) {
        if (busy) return;
        busy = true;
        zamMsg("");
        $("content").setAttribute("aria-busy", "true");
        const waitingFor = {
          lookup: t("Đang tra cứu tên và ảnh trên Roblox…", "Looking up the name and artwork on Roblox…"),
          verify: t("Đang xác thực với Zam Manager…", "Verifying with Zam Manager…"),
          scan: t("Đang quét ứng dụng trên thiết bị…", "Scanning apps on the device…")
        };
        const progressText = waitingFor[a] || (["basic", "advanced"].includes(a) ? waitingFor.scan : "");
        $("pending").textContent = progressText;
        $("pending").classList.toggle("off", !progressText);
        try {
          if (a === "vi" || a === "en") {
            lang = a;
            sessionStorage.setItem("zamLang", lang);
            step = 1;
          } else if (a === "back") {
            step = Math.max(0, step - 1);
          } else if (a === "guest") {
            verified = false;
            step = 2;
          } else if (a === "login") {
            loginOpen = true;
          } else if (a === "verify") {
            const data =
              loginKind === "key"
                ? { key: $("key").value }
                : { username: $("user").value, password: $("pw").value };
            await zamApi("login", data);
            verified = true;
            step = 2;
          } else if (a === "accounts") {
            accountPanel = true;
            packs = [];
            await zamScan();
          } else if (a === "accountBack") {
            accountPanel = false;
          } else if (a === "openAccount") {
            const r = await zamApi("account",{pkg:target});
            lastError = r.message;
          } else if (a === "restore") {
            await zamApi("restore");
            lastError = "dpiRestored";
          } else if (a === "shortcutYes" || a === "shortcutNo") {
            await zamApi("shortcut",{yes:a === "shortcutYes"});
            snapshot = await zamApi("status");
          } else if (a === "basic" || a === "advanced") {
            advanced = a === "advanced";
            expanded = false;
            step = 3;
            scanDone = false;
            packs = [];
            selected.clear();
            zamDraw();
            await zamScan();
          } else if (a === "scan") {
            await zamScan();
          } else if (a === "confirmPacks") {
            if (!selected.size) throw Error("selectApps");
            if (advanced && !zamValid()) throw Error("invalidSettings");
            step = 4;
          } else if (a === "lookup") {
            place = null;
            const shared = await zamApi("place", { id: placeInput.trim() });
            if (advanced) {
              for (const pkg of selected) {
                const value = overrides[pkg];
                if (value?.id) overrides[pkg] = await zamApi("place", { id: value.id });
              }
            }
            place = shared;
          } else if (a === "start") {
            await zamApi("start", {
              packages: packs.filter((p) => selected.has(p)),
              place: place.id,
              overrides: advanced
                ? Object.fromEntries(
                    [...selected].filter((p) => overrides[p]?.id).map((p) => [p, overrides[p].id]),
                  )
                : {},
              options: advanced ? opts : defaults, hook: hookUrl.trim(), lang,
            });
            hookUrl = "";
            snapshot = await zamApi("status");
            step = 5;
          } else if (a === "stop") {
            await zamApi("stop");
            snapshot = await zamApi("status");
          } else if (a === "exit") {
            if (
              !confirm(
                t("Dừng phiên và tắt tool local?", "Stop the session and shut down the local tool?"),
              )
            )
              return;
            await zamApi("exit");
            clearInterval(timer);
            $("content").innerHTML = "";
            zamMsg("closed");
            return;
          } else if (a === "again") {
            step = 2;
            place = null;
          } else {
            await zamApi("action", { pkg: target, action: a });
            snapshot = await zamApi("status");
          }
          zamDraw();
        } catch (e) {
          zamDraw();
          zamMsg(e.message);
        } finally {
          busy = false;
          $("content").removeAttribute("aria-busy");
          $("pending").classList.add("off");
        }
      }
      document.addEventListener("click", (e) => {
        const b = e.target.closest("[data-act]");
        if (b) zamDo(b.dataset.act, b.dataset.target);
      });
      document.addEventListener("submit", (e) => {
        e.preventDefault();
        zamDo("verify");
      });
      document.addEventListener(
        "toggle",
        (e) => {
          if (e.target.id === "settings") expanded = e.target.open;
        },
        true,
      );
      document.addEventListener("input", (e) => {
        const x = e.target;
        if (x.id === "hook") hookUrl = x.value;
        if (x.dataset.custom) {
          overrides[x.dataset.custom] = { id: x.value.trim() };
          place = null;
          document.querySelector(".place")?.remove();
          document.querySelector("[data-act=start]").disabled = true;
          x.nextElementSibling.textContent = x.value
            ? t("Cần kiểm tra ID", "Check this ID")
            : t("Dùng Place chung", "Shared Place");
        }
        if (x.id === "filter") {
          filter = x.value;
          selected = new Set(packs.filter((p) => p.toLowerCase().includes(filter.toLowerCase())));
          $("packlist").innerHTML = zamPacks();
        }
        if (x.dataset.opt) opts[x.dataset.opt] = x.type === "checkbox" ? x.checked : x.valueAsNumber;
        if (x.dataset.opt === "customDpi") {
          $("customDensity").hidden = !x.checked;
          if (!x.checked) {
            opts.dpi = defaults.dpi;
            $("customDensity").querySelector("input").value = opts.dpi;
          }
        }
        if (x.id === "placeId") {
          placeInput = x.value;
          place = null;
          $("preset").value = presets[placeInput] ? placeInput : "";
          document.querySelector(".place")?.remove();
          document.querySelector("[data-act=start]").disabled = true;
        }
      });
      document.addEventListener("change", (e) => {
        const x = e.target;
        if (x.dataset.pkg) {
          x.checked ? selected.add(x.dataset.pkg) : selected.delete(x.dataset.pkg);
          $("packlist").innerHTML = zamPacks();
        }
        if (x.id === "method") {
          loginKind = x.value;
          zamDraw();
        }
        if (x.id === "preset") {
          placeInput = x.value;
          place = null;
          zamDraw();
          if (placeInput) zamDo("lookup");
        }
      });
      async function zamPoll() {
        if (busy || step !== 5) return;
        try {
          const s = await zamApi("status");
          if (step !== 5 || busy) return;
          snapshot = s;
          $("content").innerHTML = zamMonitor();
          if (lastError === "offline") zamMsg("");
        } catch (e) {
          zamMsg(e.message);
        }
      }
      (async () => {
        zamDraw();
        try {
          snapshot = await zamApi("status");
          if (["running", "stopping", "stopped"].includes(snapshot.phase)) step = 5;
          zamDraw();
        } catch (e) {
          zamMsg(e.message);
        }
        timer = setInterval(zamPoll, 1800);
      })();
    </script>
  </body>
</html>
'''


class ZamError(Exception):
    """A bilingual message key for the UI."""


class ZamNoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def zam_json(url, payload=None, headers=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(url, data=data, headers={
        "User-Agent": "ZamRejoin/1.0", "Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.build_opener(ZamNoRedirect()).open(request, timeout=7) as response:
            return json.loads(response.read(512 * 1024))
    except urllib.error.HTTPError as exc:
        raise ZamError("invalidAccount" if url.startswith(ZAM_MANAGER) and exc.code in (401, 403)
                       else "serviceError") from None
    except (OSError, ValueError):
        raise ZamError("serviceError") from None


def zam_login(data):
    key = data.get("key", "")
    if not key:
        user, password = data.get("username"), data.get("password")
        if not all(isinstance(i, str) and 0 < len(i) <= 512 for i in (user, password)):
            raise ZamError("invalidAccount")
        reply = zam_json(ZAM_MANAGER + "login", {"username": user, "password": password})
        if not isinstance(reply, dict) or reply.get("success") is not True:
            raise ZamError("invalidAccount")
        key = (reply.get("user") or {}).get("api_key")
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{1,512}", key):
        raise ZamError("invalidAccount")
    reply = zam_json(ZAM_MANAGER + "check_api", headers={"X-API-KEY": key})
    if not isinstance(reply, dict) or reply.get("valid") is not True:
        raise ZamError("invalidAccount")
    return {"verified": True}


def zam_place(place, preview):
    if not isinstance(place, str) or not re.fullmatch(r"[1-9][0-9]{0,18}", place):
        raise ZamError("invalidPlace")
    result = {"id": place, "name": ZAM_PRESETS.get(place, ""), "image": "", "source": "catalog"}
    try:
        universe = int(zam_json(f"https://apis.roblox.com/universes/v1/places/{place}/universe")["universeId"])
        game = zam_json(f"https://games.roblox.com/v1/games?universeIds={universe}")["data"][0]
        result.update(name=str(game["name"])[:160], source="roblox", root=str(game.get("rootPlaceId")))
        if result["root"] != place:
            try:
                asset = zam_json(f"https://economy.roblox.com/v2/assets/{place}/details")
                if asset.get("AssetTypeId") == 9 and asset.get("Name"):
                    result.update(name=str(asset["Name"])[:160], source="place")
            except (ZamError, AttributeError):
                pass
    except (KeyError, IndexError, TypeError, ValueError, ZamError):
        if place in ZAM_PRESETS:
            return result
        raise ZamError("placeUnavailable") from None
    try:
        url = f"https://thumbnails.roblox.com/v1/games/icons?universeIds={universe}&size=150x150&format=Png"
        thumb = zam_json(url)["data"][0]
        if thumb.get("state") == "Completed" and re.fullmatch(r"https://[\w.-]+\.rbxcdn\.com/[^\s]+", thumb["imageUrl"]):
            result["image"] = thumb["imageUrl"]
    except (KeyError, IndexError, TypeError, ZamError):
        pass
    return result


def zam_root(*args, timeout=10, allow_empty=False):
    command = shlex.join(["/system/bin/" + args[0], *map(str, args[1:])])
    try:
        r = subprocess.run(["su", "-c", command], capture_output=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        raise ZamError("deviceError") from None
    if r.returncode and not (allow_empty and r.returncode == 1 and not r.stderr.strip()):
        raise ZamError("deviceError")
    return r.stdout


def zam_event(line):
    if re.search(r"(?i)teleport(?:ing|started|::| initiated)|beginTeleport|server hop", line):
        return "hop"
    if re.search(r"(?i)join (?:succeeded|complete)|joined game|fully.?connected|connection accepted from|game_join_loadtime", line):
        return "joined"
    if re.search(r"(?i)(?:error\s*(?:code)?|disconnect(?:ed)?\s*(?:reason|code)?)\s*[:= (]*\b(?:267|268|273|280|600)\b", line):
        return "attention"
    if re.search(r"(?i)(?:error\s*(?:code)?|disconnect(?:ed)?\s*(?:reason|code)?)\s*[:= (]*\b(?:266|277|278|279|285|529|610|769|772|773)\b|connection (?:lost|timed out)", line):
        return "network"
    return ""


def zam_latest_event(lines):
    event = ""
    for line in lines:
        signal_key = zam_event(line)
        if signal_key and not (event == "hop" and signal_key == "network"):
            event = signal_key
    return event


class ZamDevice:
    def __init__(self, preview):
        self.preview = preview
        self.demo = {}
        self.demo_launch = {}
        self.components = {}
        self.density_file = Path.home() / ".zam-rejoin-density"
        self.cpu_prev = None
        self.log_offsets = {}
        self.android_user = "0"

    def zam_scan(self):
        if self.preview:
            return ["com.roblox.client", "com.zam.vip01", "com.zam.vip02"]
        if zam_root("id", "-u", timeout=30).strip() != "0":
            raise ZamError("rootError")
        current_user = zam_root("am", "get-current-user").strip()
        if not current_user.isdecimal():
            raise ZamError("deviceError")
        self.android_user = current_user
        # Ask PackageManager for handlers of the actual launch intent. A substring alone
        # can never add an application. Require Roblox namespace evidence for a clone.
        raw = zam_root("cmd", "package", "query-activities", "--components", "--user", "current",
                       "-a", "android.intent.action.VIEW", "-d", "roblox://placeID=2753915549")
        eligible = {}
        for pkg, activity in re.findall(r"(?m)^\s*([\w.]+)/([\w.$]+)\s*$", raw):
            if not ZAM_PACK.fullmatch(pkg) or pkg in eligible:
                continue
            cls = pkg + activity if activity.startswith(".") else activity
            if pkg not in ZAM_ORIGINAL and not cls.startswith("com.roblox.client."):
                dump = zam_root("dumpsys", "package", pkg)
                if not re.search(r"/com\.roblox\.client\.(?:Activity|start\.|Game|Launch|Roblox)", dump):
                    continue
            eligible[pkg] = pkg + "/" + activity
        self.components = eligible
        return sorted(eligible)

    def zam_read_dpi(self):
        raw = zam_root("wm", "density")
        physical = re.search(r"(?mi)^\s*Physical density:\s*(\d+)\s*$", raw)
        override = re.search(r"(?mi)^\s*Override density:\s*(\d+)\s*$", raw)
        if not physical:
            raise ZamError("densityError")
        return int(physical[1]), int(override[1]) if override else None

    def zam_density(self, dpi):
        if self.preview:
            return
        physical, override = self.zam_read_dpi()
        current = override or physical
        if current == dpi:
            return
        # Keep the original across consecutive sessions, but honor a later manual adjustment.
        previous = current
        if self.density_file.exists():
            try:
                record = json.loads(self.density_file.read_text(encoding="ascii"))
                if isinstance(record, dict) and record.get("applied") == current:
                    previous = int(record["before"])
            except (ValueError, KeyError, TypeError):
                pass
        zam_atomic(self.density_file, json.dumps({"before": previous, "applied": dpi, "manual": True}).encode(), 0o600)
        zam_root("wm", "density", dpi)
        physical, override = self.zam_read_dpi()
        if (override or physical) != dpi:
            raise ZamError("densityError")

    def zam_migrate_density(self):
        if self.preview or not self.density_file.is_file():
            return False
        try:
            record = json.loads(self.density_file.read_text(encoding="ascii"))
        except (ValueError, UnicodeError):
            return False
        if not isinstance(record, dict) or set(record) != {"before", "applied"}:
            return False
        if any(type(v) is not int or not 72 <= v <= 2000 for v in record.values()):
            return False
        _, override = self.zam_read_dpi()
        if override == record["applied"]:
            self.zam_restore()
            return True
        # The owner already changed the display. Preserve that choice on future starts.
        record["manual"] = True
        zam_atomic(self.density_file, json.dumps(record).encode(), 0o600)
        return False

    def zam_restore(self):
        if self.preview:
            return
        if not self.density_file.is_file():
            raise ZamError("noSavedDpi")
        old = self.density_file.read_text(encoding="ascii").strip()
        physical, _ = self.zam_read_dpi()
        if old.startswith("{"):
            try:
                old = str(json.loads(old)["before"])
            except (ValueError, KeyError, TypeError):
                raise ZamError("densityError") from None
        if old == "reset":
            old = str(physical)
        if not re.fullmatch(r"[1-9][0-9]{1,4}", old):
            raise ZamError("densityError")
        zam_root("wm", "density", "reset" if int(old) == physical else old)
        physical, override = self.zam_read_dpi()
        if (override or physical) != int(old):
            raise ZamError("densityError")
        self.density_file.unlink()

    def zam_launch(self, pkg, place):
        if self.preview:
            self.demo_launch[pkg] = time.monotonic()
            self.demo[pkg] = ""
            return
        self.zam_file_signal(pkg, baseline=True)
        intent = ["--user", "current", "-a", "android.intent.action.VIEW",
                  "-d", "roblox://placeID=" + place, "-n", self.components[pkg]]
        reply = zam_root("am", "start", *intent)
        if re.search(r"(?i)error|exception|unknown option", reply):
            raise ZamError("launchError")

    def zam_account(self, pkg):
        if self.preview:
            return {"message": "accountPreview"}
        raw = zam_root("cmd", "package", "resolve-activity", "--brief", "--user", "current",
                       "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER", "-p", pkg)
        match = re.search(r"(?m)^" + re.escape(pkg) + r"/[\w.$]+$", raw)
        if not match:
            raise ZamError("launchError")
        result = zam_root("am", "start", "--user", "current", "-n", match[0])
        if re.search(r"(?i)error|exception", result):
            raise ZamError("launchError")
        return {"message": "accountOpened"}

    def zam_file_signal(self, pkg, baseline=False):
        # Inspect only appended bytes of regular logs directly inside this app's log directory.
        # Preserve a per-package offset across polls. Baseline old logs before every launch.
        if pkg not in self.components:
            return ""
        directory = f"/data/user/{self.android_user}/{pkg}/files/logs"
        previous, offset = self.log_offsets.get(pkg, ("-", 0))
        script = r'''
dir=$1
resolved=$(readlink -f "$dir") || exit 0
if [ "$resolved" != "$dir" ]; then
    case "$dir" in
        /data/user/0/*) [ "$resolved" = "/data/data/${dir#/data/user/0/}" ] || exit 0 ;;
        *) exit 0 ;;
    esac
fi
[ -d "$dir" ] || exit 0
newest=""
for file in "$dir"/*.log; do
    [ -f "$file" ] && [ ! -L "$file" ] || continue
    if [ -z "$newest" ] || [ "$file" -nt "$newest" ]; then newest=$file; fi
done
[ -n "$newest" ] || exit 0
meta=$(stat -c '%i %s' "$newest") || exit 0
inode=${meta% *}
size=${meta#* }
printf '%s %s\n' "$inode" "$size"
[ "$4" = "read" ] || exit 0
start=0
if [ "$inode" = "$2" ] && [ "$3" -le "$size" ]; then start=$3; fi
count=$((size - start))
[ "$count" -gt 0 ] || exit 0
[ "$count" -le 16384 ] || count=16384
tail -c "$count" "$newest"
'''
        try:
            raw = zam_root("sh", "-c", script, "zam", directory, previous, offset,
                           "base" if baseline else "read")
        except ZamError:
            return ""
        head, _, body = raw.partition("\n")
        meta = re.fullmatch(r"(\d+) (\d+)", head)
        if not meta:
            return ""
        self.log_offsets[pkg] = (meta[1], int(meta[2]))
        return zam_latest_event(body.splitlines())

    def zam_probe(self, pkg, since):
        if self.preview:
            event = self.demo.pop(pkg, "")
            if event == "dead":
                self.demo_launch.pop(pkg, None)
            if pkg not in self.demo_launch:
                return False, "", since
            if not event and time.monotonic() - self.demo_launch[pkg] > 1:
                event = "joined"
            return True, event, since
        pid = zam_root("pidof", pkg, allow_empty=True).split()
        if not pid:
            return False, "", since
        if not pid[0].isdigit():
            raise ZamError("deviceError")
        file_event = self.zam_file_signal(pkg)
        try:
            raw = zam_root("logcat", "-d", "-t", "300", "-v", "epoch", "--pid=" + pid[0])
        except ZamError:
            return True, file_event, since
        lines, latest = [], since
        for line in raw.splitlines():
            match = re.match(r"^\s*(\d+\.\d+)\s", line)
            if match and float(match[1]) > since:
                latest = max(latest, float(match[1]))
                lines.append(line)
        event = zam_latest_event(lines)
        return True, ("hop" if "hop" in (event, file_event) else event or file_event), latest

    def zam_metrics(self):
        if self.preview:
            return {"cpu": None, "ram": None}
        mem = dict(re.findall(r"(?m)^(\w+):\s*(\d+)", zam_root("cat", "/proc/meminfo")))
        fields = list(map(int, zam_root("head", "-1", "/proc/stat").split()[1:9]))
        total, idle = sum(fields), sum(fields[3:5])
        cpu = None
        if self.cpu_prev and total > self.cpu_prev[0]:
            cpu = round(100 * (1 - (idle - self.cpu_prev[1]) / (total - self.cpu_prev[0])))
        self.cpu_prev = total, idle
        return {"cpu": cpu, "ram": round((int(mem["MemTotal"]) - int(mem["MemAvailable"])) / 1048576, 2)}


ZAM_WEBHOOK_PERIOD = 300


def zam_hook_url(value):
    if not value:
        return ""
    if not isinstance(value, str) or not re.fullmatch(
        r"https://discord\.com/api/(?:v\d+/)?webhooks/[0-9]{15,21}/[A-Za-z0-9_-]{30,200}", value
    ):
        raise ZamError("badHook")
    return value


def zam_send_report(url, state, lang):
    rows = state["rows"]
    online = sum(row["status"] == "online" for row in rows)
    values = [("Tab online", f"{online}/{len(rows)}"), ("RAM", "—" if state["ram"] is None else f"{state['ram']} GiB"),
              ("CPU", "—" if state["cpu"] is None else f"{state['cpu']}%"),
              ("Thời gian" if lang == "vi" else "Uptime", f"{state['elapsed']//60} min")]
    body = {"username": "Zam Rejoin", "allowed_mentions": {"parse": []}, "embeds": [{
        "title": "Zam Rejoin · " + ("Báo cáo 5 phút" if lang == "vi" else "5-minute report"),
        "url": "https://zam2109shop.vn/", "color": 0x596DBC,
        "fields": [{"name": k, "value": v, "inline": True} for k, v in values],
        "footer": {"text": "zam2109 × anyne  ·  zam2109shop.vn"}}]}
    req = urllib.request.Request(zam_hook_url(url), data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "ZamRejoin/2"})
    with urllib.request.build_opener(ZamNoRedirect()).open(req, timeout=6) as response:
        if not 200 <= response.status < 300:
            raise OSError("webhook")


def zam_shortcut(preview):
    if preview:
        return {"message": "shortcutPreview"}
    # Termux:Widget runs this private script even after the previous web session ends.
    folder = Path.home() / ".shortcuts"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    dest = folder / "Zam Rejoin"
    command = Path(os.environ.get("PREFIX", sys.prefix)) / "bin" / "zam"
    if not command.exists():
        raise ZamError("installFirst")
    data = ("#!/data/data/com.termux/files/usr/bin/sh\nexec " + shlex.quote(str(command)) + "\n").encode()
    if os.path.lexists(dest) and (dest.is_symlink() or not dest.is_file() or dest.read_bytes() != data):
        raise ZamError("shortcutConflict")
    zam_atomic(dest, data, 0o700)
    return {"message": "shortcutSaved"}


class ZamSession:
    def __init__(self, device):
        self.device = device
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.thread = None
        self.phase = "idle"
        self.rows = {}
        self.events = collections.deque(maxlen=90)
        self.actions = collections.deque()
        self.eligible = []
        self.places = {}
        self.metrics = {"ram": None, "cpu": None}
        self.started = self.ended = 0
        self.options = ZAM_DEFAULT.copy()
        self.place = ""
        self.shortcut_answer = ""

    def zam_note(self, key, pkg=""):
        with self.lock:
            self.events.appendleft([int(time.time()), key, pkg])

    def zam_change(self, pkg, state):
        with self.lock:
            row = self.rows[pkg]
            if row["status"] != state:
                row.update(status=state, changed=time.monotonic())
                self.zam_note(state, pkg)

    def zam_scan(self):
        with self.lock:
            if self.phase in ("running", "stopping"):
                raise ZamError("busy")
            self.eligible = self.device.zam_scan()
            return self.eligible.copy()

    def zam_start(self, data):
        with self.lock:
            if self.thread and self.thread.is_alive():
                raise ZamError("busy")
            packages = data.get("packages")
            if (not isinstance(packages, list) or not packages or len(packages) > 64
                    or any(not isinstance(p, str) or p not in self.eligible for p in packages)
                    or len(set(packages)) != len(packages)):
                raise ZamError("selectApps")
            if data.get("place") not in self.places:
                raise ZamError("invalidPlace")
            overrides = data.get("overrides", {})
            if (not isinstance(overrides, dict) or any(pkg not in packages or place not in self.places
                                                      for pkg, place in overrides.items())):
                raise ZamError("invalidPlace")
            options = data.get("options", {})
            if not isinstance(options, dict):
                raise ZamError("invalidSettings")
            config = {**ZAM_DEFAULT, **options}
            if type(config["customDpi"]) is not bool or any(
                type(config[k]) is not int or not lo <= config[k] <= hi for k, (lo, hi) in ZAM_LIMITS.items()
            ):
                raise ZamError("invalidSettings")
            hook = zam_hook_url(data.get("hook", ""))
            self.shortcut_answer = ""
            self.options, self.place = config, data["place"]
            self.clones = [pkg for pkg in packages if pkg not in ZAM_ORIGINAL]
            self.rows = {pkg: {"status": "queued", "attempts": 0, "launched": False,
                               "place": overrides.get(pkg, self.place),
                               "changed": 0, "cursor": 0, "confirm": 0, "protected": 0,
                               "missing": 0, "next": 0} for pkg in packages}
            self.started, self.ended = time.monotonic(), 0
            self.events.clear()
            self.actions.clear()
            self.stop.clear()
            self.phase = "running"
            self.thread = threading.Thread(target=self.zam_run, args=(hook, data.get("lang", "vi")), daemon=False)
            self.thread.start()

    def zam_open(self, pkg):
        row = self.rows[pkg]
        with self.lock:
            row["attempts"] += 1
            row.update(cursor=time.time(), confirm=0, protected=0, missing=0, netfault=False)
        try:
            self.device.zam_launch(pkg, row["place"])
        except ZamError:
            self.zam_change(pkg, "launchError")
            return
        with self.lock:
            row["launched"] = True
        self.zam_change(pkg, "joining")

    def zam_observe(self, pkg):
        row, now = self.rows[pkg], time.monotonic()
        grace = 4 if self.device.preview else self.options["grace"]
        settle = 1 if self.device.preview else self.options["settle"]
        status = row["status"]
        if status in ("queued", "skipped", "attention", "launchError"):
            return
        if status == "cooldown":
            if now >= row["next"]:
                self.zam_open(pkg)
            return
        alive, event, row["cursor"] = self.device.zam_probe(pkg, row["cursor"])
        if event == "hop":
            row.update(protected=now + grace, confirm=0, missing=0, netfault=False)
            self.zam_change(pkg, "hopping")
            return
        if event == "attention":
            self.zam_change(pkg, "attention")
            return
        if alive and event == "joined":
            if not row["confirm"]:
                row["confirm"] = now
            row.update(missing=0, protected=0)
            if status != "online":
                self.zam_change(pkg, "stabilizing")
                status = "stabilizing"
        if now < row["protected"]:
            return
        if status == "hopping" and alive and not event:
            self.zam_change(pkg, "uncertain")
            return
        if not alive or event == "network":
            if not row["missing"]:
                row["missing"] = now
            row["confirm"] = 0
            self.zam_change(pkg, "observing")
        elif status == "observing" and not row.get("netfault"):
            # A process can reappear between samples during a normal teleport.
            row["missing"] = 0
            self.zam_change(pkg, "uncertain")
        if event == "network":
            row["netfault"] = True
        if event in ("joined", "hop"):
            row["netfault"] = False
        if row["missing"] and now - row["missing"] >= grace:
            if row["attempts"] >= self.options["retries"] + 1:
                self.zam_change(pkg, "attention")
            else:
                row["next"] = now + (1 if self.device.preview else min(120, 5 * 2 ** (row["attempts"] - 1)))
                self.zam_change(pkg, "cooldown")
        elif alive and row["confirm"] and now - row["confirm"] >= settle:
            self.zam_change(pkg, "online")
        elif status == "joining" and now - row["changed"] >= grace:
            self.zam_change(pkg, "uncertain")

    def zam_action(self, pkg, action):
        with self.lock:
            if self.phase != "running" or pkg not in self.rows:
                raise ZamError("busy")
            if action not in ("confirm", "skip", "retry", "hop", "dead", "network"):
                raise ZamError("invalidSettings")
            if action in ("hop", "dead", "network") and not self.device.preview:
                raise ZamError("invalidSettings")
            self.actions.append((pkg, action))

    def zam_apply(self):
        with self.lock:
            actions = list(self.actions)
            self.actions.clear()
        for pkg, action in actions:
            row = self.rows[pkg]
            if action == "skip":
                self.zam_change(pkg, "skipped")
            elif action == "confirm" and row["status"] in ("uncertain", "joining", "stabilizing"):
                row.update(confirm=time.monotonic(), missing=0, netfault=False)
                self.zam_change(pkg, "online")
            elif action == "retry" and row["status"] in ("attention", "launchError", "skipped", "uncertain"):
                row.update(attempts=0, netfault=False)
                self.zam_open(pkg)
            elif action in ("hop", "dead", "network"):
                self.device.demo[pkg] = action

    def zam_reports(self, url, lang, ended):
        next_report = time.monotonic() + ZAM_WEBHOOK_PERIOD
        while not ended.wait(max(0, next_report - time.monotonic())):
            if self.stop.is_set():
                return
            try:
                zam_send_report(url, self.zam_status(), lang)
                self.zam_note("hookSent")
            except (OSError, ValueError, http.client.HTTPException):
                self.zam_note("hookFailed")
            next_report += ZAM_WEBHOOK_PERIOD
            if next_report <= time.monotonic():
                next_report = time.monotonic() + ZAM_WEBHOOK_PERIOD

    def zam_run(self, hook="", lang="vi"):
        ended = threading.Event()
        reporter = None
        last_metrics = 0
        try:
            if self.options["customDpi"] and len(self.clones) == len(self.rows):
                self.device.zam_density(self.options["dpi"])
            if hook:
                reporter = threading.Thread(target=self.zam_reports, args=(hook, lang, ended), daemon=True)
                reporter.start()
            while not self.stop.is_set():
                self.zam_apply()
                for pkg in self.rows:
                    if self.stop.is_set():
                        break
                    try:
                        self.zam_observe(pkg)
                    except ZamError:
                        if self.rows[pkg].get("probeOk", True):
                            self.zam_note("probeError", pkg)
                        self.rows[pkg]["probeOk"] = False
                    else:
                        self.rows[pkg]["probeOk"] = True
                if self.stop.is_set():
                    break
                waiting = any(r["status"] in ("joining", "stabilizing", "observing", "uncertain",
                                               "hopping", "cooldown", "launchError", "attention")
                              for r in self.rows.values())
                if not waiting:
                    pkg = next((p for p, r in self.rows.items() if r["status"] == "queued"), None)
                    if pkg:
                        self.zam_open(pkg)
                if time.monotonic() - last_metrics >= 5:
                    try:
                        self.metrics = self.device.zam_metrics()
                    except (ZamError, KeyError, ValueError):
                        self.metrics = {"cpu": None, "ram": None}
                    last_metrics = time.monotonic()
                self.stop.wait(.35 if self.device.preview else self.options["poll"])
        except Exception as exc:
            self.zam_note(str(exc) if isinstance(exc, ZamError) else "deviceError")
        finally:
            ended.set()
            if reporter:
                reporter.join()
            with self.lock:
                self.phase, self.ended = "stopped", time.monotonic()
                self.zam_note("stopped")

    def zam_stop(self):
        with self.lock:
            if self.phase == "running":
                self.phase = "stopping"
            self.stop.set()

    def zam_status(self):
        with self.lock:
            return {"phase": self.phase, "preview": self.device.preview, "place": self.place,
                    "shortcut": self.shortcut_answer,
                    "elapsed": int((self.ended or time.monotonic()) - self.started) if self.started else 0,
                    "rows": [{"pkg": p, **{k: r[k] for k in ("status", "attempts", "launched", "place")}}
                             for p, r in self.rows.items()],
                    "events": list(self.events), **self.metrics}


class ZamHTTP(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def zam_send(self, code, body, mime="application/json"):
        raw = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src https://*.rbxcdn.com data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        with contextlib.suppress(BrokenPipeError, ConnectionResetError):
            self.wfile.write(raw)

    def do_GET(self):
        if self.headers.get("Host") != self.server.zam_host:
            self.zam_send(404, {})
            return
        challenge = re.fullmatch(r"/instance/([0-9a-f]{32})", self.path)
        if challenge:
            proof = hmac.digest(self.server.zam_token.encode(), challenge[1].encode(), "sha256")
            self.zam_send(200, {"proof": proof.hex()})
        elif self.path == "/":
            self.zam_send(200, ZAM_HTML, "text/html")
        else:
            self.zam_send(404, {})

    def do_POST(self):
        host = self.server.zam_host
        if (self.headers.get("Host") != host or self.headers.get("Origin") != "http://" + host
                or not hmac.compare_digest(self.headers.get("X-Zam-Session", "").encode(), self.server.zam_token.encode())):
            self.zam_send(403, {"error": "noAccess"})
            return
        session = self.server.zam_session
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 32768:
                raise ZamError("invalidSettings")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ZamError("invalidSettings")
            result = {}
            if self.path == "/api/status":
                result = session.zam_status()
            elif self.path == "/api/scan":
                result = {"packages": session.zam_scan()}
            elif self.path == "/api/place":
                result = zam_place(data.get("id"), session.device.preview)
                with session.lock:
                    session.places[result["id"]] = result
            elif self.path == "/api/login":
                result = zam_login(data)
            elif self.path == "/api/account":
                with session.lock:
                    if session.phase in ("running", "stopping") or data.get("pkg") not in session.eligible:
                        raise ZamError("selectApps")
                    result = session.device.zam_account(data["pkg"])
            elif self.path == "/api/restore":
                with session.lock:
                    if session.phase in ("running", "stopping"):
                        raise ZamError("busy")
                    session.device.zam_restore()
            elif self.path == "/api/shortcut":
                with session.lock:
                    if session.phase == "idle" or type(data.get("yes")) is not bool:
                        raise ZamError("invalidSettings")
                    result = zam_shortcut(session.device.preview) if data["yes"] else {}
                    session.shortcut_answer = result.get("message", "declined")
            elif self.path == "/api/start":
                session.zam_start(data)
            elif self.path == "/api/action":
                session.zam_action(data.get("pkg"), data.get("action"))
            elif self.path == "/api/stop":
                session.zam_stop()
            elif self.path == "/api/exit":
                session.zam_stop()
                threading.Thread(target=self.server.shutdown, daemon=True).start()
            else:
                self.zam_send(404, {})
                return
            self.zam_send(200, result)
        except ZamError as exc:
            self.zam_send(400, {"error": str(exc)})
        except (ValueError, TypeError, KeyError, AttributeError):
            self.zam_send(400, {"error": "invalidSettings"})
        except OSError:
            self.zam_send(503, {"error": "deviceError"})


def zam_prerequisites(device, report):
    import ssl
    report(20, f"Python {sys.version_info.major}.{sys.version_info.minor} · HTTP / JSON")
    ssl.create_default_context()
    report(40, "TLS · chứng chỉ HTTPS")
    if device.preview:
        report(70, "PC · chế độ xem thử")
    else:
        if not shutil.which("termux-open-url"):
            report(50, "Đang cài termux-tools…")
            try:
                subprocess.run(["pkg", "install", "-y", "termux-tools"], check=True,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
            except (OSError, subprocess.SubprocessError):
                raise ZamError("Không cài được termux-tools. Chạy pkg install termux-tools rồi mở lại.") from None
        report(65, "Android · đang kiểm tra quyền root")
        try:
            if zam_root("id", "-u", timeout=45).strip() != "0":
                raise ZamError("rootError")
        except ZamError:
            raise ZamError("Cấp quyền root (su) cho Termux rồi chạy lại. / Grant Termux root and retry.") from None
        if device.zam_migrate_density():
            report(80, "Đã khôi phục DPI trước khi bản cũ đổi hiển thị.")
    report(90, "Bảng điều khiển local · 127.0.0.1")
    report(100, "Hoàn tất kiểm tra và cài đặt")



ZAM_CLEAR = "\033[0m\033[?6l\033[r\033[2J\033[3J\033[H"


def zam_layout(cols, rows, pct, logs, remaining):
    width = max(1, min(68, cols - 2))
    lines = []
    def zam_line(value, color):
        lines.extend((line, color) for line in textwrap.wrap(value, width) or [""])
    if rows >= 13:
        zam_line("CẢM ƠN BẠN ĐÃ SỬ DỤNG TOOL CỦA CHÚNG TÔI", "1;93")
        zam_line("Tool được làm bởi: zam2109 và anyne", "1;96")
        zam_line("Tham gia server Discord: https://discord.gg/EbxdTtEvht", "1;95")
        zam_line("Shop chính thức: https://zam2109shop.vn/", "1;92")
        zam_line("", "0")
    zam_line("All Done!" if remaining is not None else "Đang check mọi thứ cần thiết để chạy tool…", "1;96")
    slots = min(32, width - 8)
    if slots >= 1:
        fill = pct * slots // 100
        zam_line(f"[{'=' * fill}{'-' * (slots - fill)}] {pct}%", "1;93")
    inner = width - 2
    if inner >= 4:
        lines.append(("┌" + "─" * inner + "┐", "90"))
        for msg in logs:
            for part in textwrap.wrap(msg, inner):
                lines.append(("│" + part.center(inner) + "│", "37"))
        lines.append(("└" + "─" * inner + "┘", "90"))
    if remaining is not None:
        zam_line(f"Mở giao diện web sau {remaining} giây", "1;93")
    lines = lines[-max(1, rows-1):]
    top = max(1, (rows-len(lines))//2 + 1)
    return "".join(f"\033[{top+i};{max(1, (cols-len(line))//2+1)}H\033[{color}m{line}\033[0m"
                   for i, (line, color) in enumerate(lines))


def zam_splash(device, screen):
    reports = [(0, "Khởi động…")]
    def zam_report(pct, line):
        reports.append((pct, line))
        if not screen:
            print(f"[{pct:3}%] {line}", flush=True)
    if screen:
        sys.stdout.write("\033[?25l")
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(zam_prerequisites, device, zam_report)
            deadline, previous = None, None
            while True:
                if job.done():
                    job.result()
                    if deadline is None:
                        deadline = time.monotonic() + 10
                        if not screen:
                            print("All Done! Mở giao diện web sau 10 giây.", flush=True)
                seconds = None if deadline is None else max(0, math.ceil(deadline - time.monotonic()))
                if screen:
                    try:
                        cols, rows = os.get_terminal_size(sys.stdout.fileno())
                    except OSError:
                        cols, rows = 40, 16
                    reports_now = reports.copy()
                    pct = reports_now[-1][0]
                    logs = [msg for _, msg in reports_now[-(1 if seconds is not None else 2):]]
                    frame = zam_layout(cols, rows, pct, logs, seconds)
                    if frame != previous:
                        sys.stdout.write("\033[2J\033[H" + frame)
                        sys.stdout.flush()
                        previous = frame
                if seconds == 0:
                    break
                time.sleep(.1)
    finally:
        if screen:
            sys.stdout.write(ZAM_CLEAR + "\033[?25h")
            sys.stdout.flush()


def zam_atomic(path, data, mode):
    import tempfile
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if mode is not None:
            os.chmod(name, mode)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def zam_download_launcher(dest, termux_home, prefix, uid, gid, groups):
    # The legacy shop command runs this entry point with su. Return to the installing
    # Termux identity before entering the dashboard or loading the private program.
    launcher = (
        "import posix, sys\n"
        "if posix.geteuid() == 0:\n"
        f"    posix.setgroups({groups!r})\n"
        f"    posix.setgid({gid})\n"
        f"    posix.setuid({uid})\n"
        f"home = {str(termux_home)!r}\n"
        f"prefix = {str(prefix)!r}\n"
        "posix.chdir(home)\n"
        "python = prefix + '/bin/python'\n"
        "env = dict(posix.environ)\n"
        "env.update({b'HOME':home.encode(), b'PREFIX':prefix.encode(), "
        "b'TMPDIR':(prefix+'/tmp').encode(), b'PATH':(prefix+'/bin:/system/bin').encode()})\n"
        "env.pop(b'XDG_STATE_HOME', None)\n"
        "posix.execve(python, [python, '-I', home+'/.local/lib/zam-rejoin/console.py', *sys.argv[1:]], env)\n"
    )
    zam_atomic(dest, launcher.encode(), None)


def zam_install(download_launcher=False):
    import hashlib
    if not ZAM_ANDROID or not os.environ.get("PREFIX"):
        raise ZamError("Chạy --install trong Termux. / Run --install inside Termux.")
    folder = Path.home() / ".local" / "lib" / "zam-rejoin"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    installed = folder / "console.py"
    command = Path(os.environ["PREFIX"]) / "bin" / "zam"
    if os.path.lexists(command) and not (command.is_symlink() and command.resolve() == installed.resolve()):
        raise ZamError("Tên lệnh zam đã được chương trình khác sử dụng. / The zam command is already in use.")
    installer = Path(__file__).resolve()
    source = installer.read_bytes().split(b"\n", 1)[1]
    zam_atomic(installed, b"#!" + os.fsencode(sys.executable) + b"\n" + source, 0o700)
    if not os.path.lexists(command):
        command.symlink_to(installed)
    if download_launcher:
        if os.getuid() == 0:
            raise ZamError("Chạy bước cài trong Termux thường. / Run setup as the Termux user.")
        zam_download_launcher(Path("/sdcard/Download/zamtoolrejoinnewtool.py"), Path.home(),
                              Path(os.environ["PREFIX"]), os.getuid(), os.getgid(), os.getgroups())
    # Upgrade the previous published copy in place, preserving its old launch command.
    legacy = Path.home() / "zamrejoin.py"
    previous = "8d7ea64a5c4913fb265369376b0338a2562f5d38f913929fd1715172e687d621"
    if legacy.is_file() and not legacy.is_symlink() and legacy.stat().st_size < 150000:
        if hashlib.sha256(legacy.read_bytes()).hexdigest() == previous:
            shim = ("import os, sys\nfrom pathlib import Path\n"
                    "app = Path.home() / '.local/lib/zam-rejoin/console.py'\n"
                    "os.execv(sys.executable, [sys.executable, str(app), *sys.argv[1:]])\n")
            zam_atomic(legacy, shim.encode(), 0o600)
    staging = os.environ.get("TMPDIR")
    if staging and installer == (Path(staging) / "zam-install.py").resolve():
        installer.unlink(missing_ok=True)
    print("Đã cài Zam Rejoin. Gõ zam để mở. / Installed. Run zam to open.")


def zam_open_ui(url, no_browser):
    print("Zam Rejoin · zam2109 & anyne\n" + url, flush=True)
    if no_browser:
        return
    try:
        if ZAM_ANDROID:
            subprocess.Popen(["termux-open-url", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            webbrowser.open(url)
    except (OSError, webbrowser.Error):
        pass


def zam_try_lock(stream):
    try:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except (BlockingIOError, PermissionError):
        return False


def zam_read_session(path):
    try:
        data = json.loads(path.read_bytes())
        if (isinstance(data, dict) and type(data.get("port")) is int and 1 <= data["port"] <= 65535
                and re.fullmatch(r"[A-Za-z0-9_-]{43}", data.get("token", ""))):
            return data
    except (OSError, ValueError, TypeError):
        pass
    return {}


def zam_live_url(data):
    if not data.get("ready"):
        return None
    port, token = data["port"], data["token"]
    nonce = secrets.token_hex(16)
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
    try:
        conn.request("GET", "/instance/" + nonce)
        response = conn.getresponse()
        if response.status == 200:
            reply = json.loads(response.read(512))
            expected = hmac.digest(token.encode(), nonce.encode(), "sha256").hex()
            if isinstance(reply, dict) and hmac.compare_digest(expected, reply.get("proof", "")):
                return f"http://127.0.0.1:{port}/#{token}"
    except (OSError, ValueError, TypeError, http.client.HTTPException):
        pass
    finally:
        conn.close()
    return None


def zam_acquire(stream, state, no_browser):
    start = time.monotonic()
    while not zam_try_lock(stream):
        data = zam_read_session(state)
        url = zam_live_url(data)
        if url:
            zam_open_ui(url, no_browser)
            return False
        elapsed = time.monotonic() - start
        if not data and elapsed >= 3:
            raise ZamError("Phiên bản cũ đang giữ phiên. Trong tab web cũ chọn Tắt tool, "
                           "hoặc nhấn Ctrl+C ở cửa sổ Termux đã chạy bản cũ, rồi gõ zam.")
        if elapsed >= 250 or (data.get("ready") and elapsed >= 8):
            raise ZamError("Phiên đang bận. Kiểm tra cửa sổ Termux đang chạy, rồi gõ zam để mở lại.")
        if elapsed < .2:
            print("Đang kết nối lại phiên Zam Rejoin…", flush=True)
        time.sleep(.35)
    return True


def zam_main():
    parser = argparse.ArgumentParser(description="Zam Rejoin · zam2109 & anyne")
    parser.add_argument("--preview", action="store_true", help="Simulate Android tabs")
    parser.add_argument("--install", action="store_true", help="Install the private Termux command zam")
    parser.add_argument("--install-shop", action="store_true", help="Install zam and the shop's Downloads launcher")
    parser.add_argument("--no-browser", action="store_true", help="Print the URL without opening it")
    parser.add_argument("--no-intro", action="store_true", help="Print plain startup checks")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tty = sys.stdout.isatty()
    if tty:
        if os.name == "nt":
            os.system("")
        print(ZAM_CLEAR, end="", flush=True)
    if args.install or args.install_shop:
        zam_install(args.install_shop)
        return
    device = ZamDevice(args.preview or not ZAM_ANDROID)
    folder = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "zam-rejoin"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = "preview" if device.preview else "android"
    state = folder / (name + ".json")
    lock_path = folder / "preview.lock" if device.preview else Path.home() / ".zam-rejoin-lock"
    def zam_interrupt(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, zam_interrupt)
    with lock_path.open("a+b") as owner:
        if not zam_acquire(owner, state, args.no_browser):
            return
        try:
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), ZamHTTP) as server:
                server.zam_host = f"127.0.0.1:{server.server_port}"
                server.zam_token = secrets.token_urlsafe(32)
                server.zam_session = ZamSession(device)
                record = {"port": server.server_port, "token": server.zam_token, "ready": False}
                zam_atomic(state, json.dumps(record).encode(), 0o600)
                zam_splash(device, tty and not args.no_intro)
                record["ready"] = True
                zam_atomic(state, json.dumps(record).encode(), 0o600)
                zam_open_ui(f"http://{server.zam_host}/#{server.zam_token}", args.no_browser)
                try:
                    server.serve_forever(poll_interval=.25)
                finally:
                    server.zam_session.zam_stop()
                    if server.zam_session.thread:
                        server.zam_session.thread.join()
        finally:
            state.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        zam_main()
    except ZamError as zam_error:
        sys.exit(str(zam_error))
    except KeyboardInterrupt:
        pass
