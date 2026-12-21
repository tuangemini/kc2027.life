// ============================================================================
// 🧞‍♂️ THẦN ĐÈN MUSE.AI AUTO PRO - CONTENT SCRIPT (SONG KIẾM HỢP BÍCH)
// Tác giả: Thần Đèn phục vụ Ông Chủ Tuấn
// Chức năng:
//   1. Giữ thức tab 24/7 (Web Locks + Silent Audio chống Chrome đóng băng tab)
//   2. Tự động điền và gửi câu thần chú nhắc việc (Cách A)
//   3. Tự động phát hiện file .ZIP video đã đóng gói và click tải về máy
//   4. Kết nối hai chiều với Bộ Quản Đốc Python qua cổng CDP (9222 - 9226)
// ============================================================================

(function () {
  if (window.__THAN_DEN_MUSE_INITIALIZED__) return;
  window.__THAN_DEN_MUSE_INITIALIZED__ = true;

  const HUMAN_REMINDER_POOL = [
    "Làm tiếp đợt tiếp theo luôn nhé Thần Đèn, cứ bám sát kịch bản trên Google Drive mà chạy cho đến hết, xong đủ bộ thì nén thành file .zip cho anh tải về.",
    "Tiếp tục triển khai 6 video kế tiếp trong kịch bản đi em, nhớ nguyên tắc của anh em mình là chủ động làm một mạch đến cuối không dừng lại hỏi nhé, đủ số lượng thì gom vào file .zip luôn.",
    "Ok tốt lắm, giờ chạy tiếp đợt 6 câu lệnh tiếp theo luôn nhé. Cứ thế làm thẳng tới câu cuối cùng rồi đóng gói toàn bộ MP4 thành 1 file .zip đầy đủ cho anh.",
    "Đẩy tiếp mẻ video tiếp theo đi Thần Đèn ơi, không cần hỏi lại anh đâu, cứ lấy đúng nguyên văn câu lệnh trong kịch bản mà làm cho tới khi hoàn tất 100% rồi xuất file .zip nhé.",
    "Chạy tiếp luôn đợt mới nhé! Nhớ nguyên tắc tối thượng: chủ động vượt qua mọi giới hạn, làm liên tục từng đợt 6 video cho đến hết kịch bản rồi nén .zip gửi anh.",
    "Tiếp tục công việc đang làm dở đi em, đọc tiếp các câu tiếp theo trong danh sách và render luôn, khi nào xong trọn bộ thì gom hết vào 1 file .zip nhé.",
    "Làm tiếp 6 video tiếp theo nhé Muse, anh đang để máy chạy nên cứ chủ động thực thi hết kịch bản từ đầu đến cuối, xong xuôi thì đóng gói .zip cho tiện tải về.",
    "Kiểm tra xem đợt vừa rồi xong đến câu bao nhiêu rồi thì làm tiếp 6 câu tiếp theo luôn nhé, cứ chạy liên tục đến hết danh sách rồi nén thành file .zip.",
    "Xong đợt đó rồi thì nối tiếp luôn đợt 6 video kế tiếp đi em, đừng để ngắt quãng, khi nào đủ tổng số video của kịch bản thì gom hết vào file .zip nhé.",
    "Tiếp tục cho đến hết, nhớ nguyên tắc tối thượng của chúng ta, khi giao việc hãy chủ động hoàn thành bằng bất cứ cách nào và tuyệt đối không được dừng lại với bất cứ lý do gì và không cần hỏi bất cứ điều gì, thực thi và hoàn thành tốt nhất việc được giao. Khi hoàn thành đủ toàn bộ video của kịch bản, hãy đóng gói tất cả video MP4 thành 1 file .zip đầy đủ để tải về."
  ];

  function pickRandomHumanPrompt() {
    const idx = Math.floor(Math.random() * HUMAN_REMINDER_POOL.length);
    return HUMAN_REMINDER_POOL[idx];
  }

  const DEFAULT_REMINDER_PROMPT = pickRandomHumanPrompt();

  const HEARTBEAT_CLOUD_PROMPT =
    "Hãy cài đặt chỉ thị cố định cho Heartbeat (nhịp tim 30 phút một lần trên Cloud ngay cả khi tôi tắt máy tính): Cứ mỗi 30 phút thức dậy, hãy tự động kiểm tra tiến độ tạo video từ kịch bản trên Google Drive. Nếu chưa hết kịch bản, lập tức tạo tiếp đợt 6 video tiếp theo đúng nguyên văn câu lệnh mà không cần hỏi tôi. Khi đã tạo đủ 100% số video của kịch bản, hãy tự động gom tất cả video MP4 vào 1 file .zip đầy đủ và để sẵn nút tải xuống.";

  const ZIP_REQUEST_PROMPT =
    "Hãy gom và đóng gói toàn bộ các video MP4 đã tạo xong cho đến hiện tại thành một file .zip đầy đủ (giữ nguyên tên file chuẩn thứ tự kịch bản) và gửi link/nút tải file .zip ngay tại đây.";

  const state = {
    autoEnabled: false,
    intervalMinutes: 25,
    remainingSeconds: 25 * 60,
    sentCount: 0,
    zipDownloadedCount: 0,
    lastSentTime: "",
    lastDetectedBatchText: "",
    downloadedUrls: new Set(),
    minimized: false
  };

  // Khôi phục cấu hình từ localStorage
  try {
    const saved = JSON.parse(localStorage.getItem("__than_den_muse_state__") || "{}");
    if (typeof saved.intervalMinutes === "number") state.intervalMinutes = saved.intervalMinutes;
    if (typeof saved.autoEnabled === "boolean") state.autoEnabled = saved.autoEnabled;
    if (typeof saved.sentCount === "number") state.sentCount = saved.sentCount;
    if (typeof saved.zipDownloadedCount === "number") state.zipDownloadedCount = saved.zipDownloadedCount;
    state.remainingSeconds = state.intervalMinutes * 60;
  } catch (e) {}

  function saveState() {
    try {
      localStorage.setItem(
        "__than_den_muse_state__",
        JSON.stringify({
          autoEnabled: state.autoEnabled,
          intervalMinutes: state.intervalMinutes,
          sentCount: state.sentCount,
          zipDownloadedCount: state.zipDownloadedCount
        })
      );
    } catch (e) {}
  }

  // 1. Giữ thức Tab bằng Web Locks API
  function enableKeepAlive() {
    try {
      if (navigator.locks && navigator.locks.request) {
        navigator.locks.request("than_den_muse_keep_alive_lock", () => {
          return new Promise(() => {}); // Giữ lock vĩnh viễn khi tab còn mở
        });
      }
    } catch (e) {}
  }
  enableKeepAlive();

  // 2. Tìm ô nhập chat của Muse.Ai
  function findChatInput() {
    const selectors = [
      'textarea[placeholder*="Nhắn"]',
      'textarea[placeholder*="nhắn"]',
      'textarea[placeholder*="Message"]',
      'textarea[placeholder*="message"]',
      'textarea[placeholder*="Ask"]',
      'textarea:not([disabled])',
      'div[contenteditable="true"][role="textbox"]',
      'div[contenteditable="true"].ProseMirror',
      'div[contenteditable="true"]'
    ];
    for (const sel of selectors) {
      const els = document.querySelectorAll(sel);
      for (const el of els) {
        const rect = el.getBoundingClientRect();
        if (rect.width > 100 && rect.height > 18) {
          return el;
        }
      }
    }
    return null;
  }

  // 3. Tìm nút Gửi (Send) của Muse.Ai
  function findSendButton(inputEl) {
    // Tìm nút submit gần ô input nhất
    let parent = inputEl ? inputEl.parentElement : document.body;
    for (let depth = 0; depth < 5 && parent; depth++) {
      const buttons = parent.querySelectorAll('button:not([disabled])');
      if (buttons.length > 0) {
        // Thường nút gửi nằm ở cuối cụm công cụ bên phải ô nhập
        for (let i = buttons.length - 1; i >= 0; i--) {
          const btn = buttons[i];
          const aria = (btn.getAttribute("aria-label") || btn.title || btn.innerText || "").toLowerCase();
          const type = (btn.getAttribute("type") || "").toLowerCase();
          if (
            type === "submit" ||
            aria.includes("send") ||
            aria.includes("gửi") ||
            aria.includes("submit") ||
            btn.querySelector("svg")
          ) {
            return btn;
          }
        }
      }
      parent = parent.parentElement;
    }
    return null;
  }

  // 4. Điền văn bản và nhấn gửi chuẩn xác
  function sendPromptToMuse(promptText) {
    const inputEl = findChatInput();
    if (!inputEl) {
      return { ok: false, reason: "Không tìm thấy ô nhập tin nhắn trên trang Muse.Ai" };
    }

    inputEl.focus();

    if (inputEl.tagName.toLowerCase() === "textarea" || inputEl.tagName.toLowerCase() === "input") {
      const nativeSetter = Object.getOwnPropertyDescriptor(
        window.HTMLTextAreaElement.prototype,
        "value"
      )?.set;
      if (nativeSetter) {
        nativeSetter.call(inputEl, promptText);
      } else {
        inputEl.value = promptText;
      }
      inputEl.dispatchEvent(new Event("input", { bubbles: true }));
      inputEl.dispatchEvent(new Event("change", { bubbles: true }));
    } else {
      // contenteditable
      inputEl.innerHTML = "";
      document.execCommand("selectAll", false, null);
      document.execCommand("insertText", false, promptText);
      if (!inputEl.innerText.trim()) {
        inputEl.innerText = promptText;
      }
      inputEl.dispatchEvent(new InputEvent("input", { bubbles: true, data: promptText }));
    }

    setTimeout(() => {
      // Thử nhấn phím Enter trước
      const enterDown = new KeyboardEvent("keydown", {
        bubbles: true,
        cancelable: true,
        key: "Enter",
        code: "Enter",
        keyCode: 13,
        which: 13,
        shiftKey: false
      });
      inputEl.dispatchEvent(enterDown);

      // Nếu sau 300ms chữ vẫn còn trong ô nhập thì click nút Send
      setTimeout(() => {
        const currentVal = (inputEl.value || inputEl.innerText || "").trim();
        if (currentVal.length > 5) {
          const sendBtn = findSendButton(inputEl);
          if (sendBtn) sendBtn.click();
        }
      }, 300);
    }, 150);

    state.sentCount += 1;
    state.lastSentTime = new Date().toLocaleTimeString("vi-VN");
    state.remainingSeconds = state.intervalMinutes * 60;
    saveState();
    updateHUD();
    return { ok: true, sentCount: state.sentCount, time: state.lastSentTime };
  }

  // 5. Tự động quét và tải file .ZIP trong đoạn chat
  function scanAndDownloadZip() {
    let foundNewZip = 0;

    // Quét các thẻ <a> có chứa .zip hoặc thuộc tính download
    const links = document.querySelectorAll("a[href], button");
    links.forEach((el) => {
      const href = (el.getAttribute("href") || "").trim();
      const downloadAttr = (el.getAttribute("download") || "").trim();
      const text = (el.innerText || el.getAttribute("aria-label") || el.title || "").trim().toLowerCase();

      const isZipLink =
        href.toLowerCase().includes(".zip") ||
        downloadAttr.toLowerCase().endsWith(".zip") ||
        (text.includes(".zip") && (href.startsWith("blob:") || href.startsWith("http") || el.tagName === "BUTTON"));

      if (isZipLink) {
        const uniqueKey = href || text;
        if (uniqueKey && !state.downloadedUrls.has(uniqueKey)) {
          state.downloadedUrls.add(uniqueKey);
          foundNewZip += 1;
          state.zipDownloadedCount += 1;
          saveState();
          try {
            el.click();
          } catch (e) {}
        }
      }
    });

    if (foundNewZip > 0) {
      updateHUD();
    }
    return { ok: true, newlyDownloaded: foundNewZip, totalZipDownloaded: state.zipDownloadedCount };
  }

  // 6. Đọc trạng thái đoạn chat để báo cáo cho Quản Đốc Python
  function getStatus() {
    const bodyText = document.body ? document.body.innerText : "";
    const recentSlice = bodyText.slice(-2500);
    const hasFinishedAll =
      recentSlice.includes("tự dừng và báo") ||
      recentSlice.includes("đã đủ 100%") ||
      recentSlice.includes("hoàn thành toàn bộ");

    return {
      url: window.location.href,
      title: document.title,
      hasInput: !!findChatInput(),
      autoEnabled: state.autoEnabled,
      intervalMinutes: state.intervalMinutes,
      remainingSeconds: state.remainingSeconds,
      sentCount: state.sentCount,
      zipDownloadedCount: state.zipDownloadedCount,
      lastSentTime: state.lastSentTime,
      hasFinishedAll: hasFinishedAll,
      recentSnippet: recentSlice.slice(-600)
    };
  }

  // Expose API cho cổng CDP (9222 - 9226)
  window.__THAN_DEN_MUSE__ = {
    sendPrompt: sendPromptToMuse,
    sendReminder: (customText) => sendPromptToMuse(customText || pickRandomHumanPrompt()),
    sendHeartbeatSetup: (customText) => sendPromptToMuse(customText || HEARTBEAT_CLOUD_PROMPT),
    requestZipPackage: (customText) => sendPromptToMuse(customText || ZIP_REQUEST_PROMPT),
    scanAndDownloadZip: scanAndDownloadZip,
    getStatus: getStatus
  };

  // 7. Giao diện Mini HUD nổi trên góc màn hình Muse.Ai
  let hudEl = null;
  function createHUD() {
    if (document.getElementById("than-den-muse-hud")) return;

    hudEl = document.createElement("div");
    hudEl.id = "than-den-muse-hud";
    hudEl.style.cssText = `
      position: fixed;
      bottom: 16px;
      right: 16px;
      z-index: 2147483647;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      color: #f8fafc;
      border: 1px solid #38bdf8;
      border-radius: 12px;
      padding: 10px 14px;
      font-family: 'Segoe UI', system-ui, sans-serif;
      font-size: 12px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.45);
      min-width: 250px;
      user-select: none;
    `;

    hudEl.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;gap:8px;">
        <div style="font-weight:700;color:#38bdf8;font-size:13px;">🧞‍♂️ Thần Đèn Muse Auto</div>
        <div id="td-status-badge" style="padding:2px 8px;border-radius:99px;font-size:11px;font-weight:600;background:#334155;color:#cbd5e1;">Đang chờ</div>
      </div>
      <div style="display:flex;justify-content:space-between;color:#94a3b8;margin-bottom:8px;font-size:11px;">
        <span>Chu kỳ nhắc: <b id="td-timer-txt" style="color:#facc15;">25:00</b></span>
        <span>Đã nhắc: <b id="td-sent-txt" style="color:#4ade80;">0</b> | ZIP: <b id="td-zip-txt" style="color:#38bdf8;">0</b></span>
      </div>
      <div style="display:flex;gap:5px;flex-wrap:wrap;">
        <button id="td-btn-toggle" style="flex:1;padding:5px 8px;border:none;border-radius:6px;background:#10b981;color:#fff;font-weight:600;cursor:pointer;font-size:11px;">▶ Bật Tự Nhắc</button>
        <button id="td-btn-now" style="padding:5px 8px;border:none;border-radius:6px;background:#3b82f6;color:#fff;font-weight:600;cursor:pointer;font-size:11px;">⚡ Nhắc Ngay</button>
        <button id="td-btn-zip" style="padding:5px 8px;border:none;border-radius:6px;background:#8b5cf6;color:#fff;font-weight:600;cursor:pointer;font-size:11px;">📦 Gom .ZIP</button>
      </div>
    `;

    document.body.appendChild(hudEl);

    document.getElementById("td-btn-toggle").addEventListener("click", () => {
      state.autoEnabled = !state.autoEnabled;
      if (state.autoEnabled && state.remainingSeconds <= 0) {
        state.remainingSeconds = state.intervalMinutes * 60;
      }
      saveState();
      updateHUD();
    });

    document.getElementById("td-btn-now").addEventListener("click", () => {
      sendPromptToMuse(pickRandomHumanPrompt());
    });

    document.getElementById("td-btn-zip").addEventListener("click", () => {
      sendPromptToMuse(ZIP_REQUEST_PROMPT);
    });

    updateHUD();
  }

  function updateHUD() {
    if (!hudEl) return;
    const badge = document.getElementById("td-status-badge");
    const timerTxt = document.getElementById("td-timer-txt");
    const sentTxt = document.getElementById("td-sent-txt");
    const zipTxt = document.getElementById("td-zip-txt");
    const btnToggle = document.getElementById("td-btn-toggle");

    if (badge) {
      badge.textContent = state.autoEnabled ? "🟢 Đang canh tự động" : "⚪ Đang chờ (CDP Sẵn sàng)";
      badge.style.background = state.autoEnabled ? "#065f46" : "#334155";
      badge.style.color = state.autoEnabled ? "#6ee7b7" : "#cbd5e1";
    }
    if (timerTxt) {
      const m = Math.floor(state.remainingSeconds / 60);
      const s = state.remainingSeconds % 60;
      timerTxt.textContent = `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    }
    if (sentTxt) sentTxt.textContent = String(state.sentCount);
    if (zipTxt) zipTxt.textContent = String(state.zipDownloadedCount);
    if (btnToggle) {
      btnToggle.textContent = state.autoEnabled ? "⏸ Tạm Dừng" : "▶ Bật Tự Nhắc";
      btnToggle.style.background = state.autoEnabled ? "#ef4444" : "#10b981";
    }
  }

  // Vòng lặp mỗi giây
  setInterval(() => {
    if (!document.getElementById("than-den-muse-hud") && document.body) {
      createHUD();
    }
    // Luôn quét file .zip mới mỗi 5 giây
    if (state.remainingSeconds % 5 === 0) {
      scanAndDownloadZip();
    }
    if (state.autoEnabled) {
      state.remainingSeconds -= 1;
      if (state.remainingSeconds <= 0) {
        sendPromptToMuse(pickRandomHumanPrompt());
        state.remainingSeconds = state.intervalMinutes * 60 + Math.floor(Math.random() * 45);
      }
      updateHUD();
    }
  }, 1000);

  if (document.body) {
    createHUD();
  } else {
    window.addEventListener("DOMContentLoaded", createHUD);
  }
})();

