/**
 * Code_AppsScript_kc2027_Telegram.gs
 * Cong Tiep Nhan Yeu Cau Mo kc2027.life -> Google Sheets (tab Yeu_Cau_kc2027)
 * -> Telegram Bot (@TuanTuTe_AI_bot) -> GitHub Issue Private an danh (tuangemini/diamond-xai-2027-vault).
 *
 * BAO MAT TUYET DOI:
 * - Khong ghi cung TG_TOKEN, TG_CHAT_ID, GH_PAT trong code.
 * - Luu tat ca bi mat tai: Project Settings -> Script Properties:
 *     + TG_TOKEN    : Bot Token cua @TuanTuTe_AI_bot
 *     + TG_CHAT_ID  : Chat ID nhan thong bao cua Tuan Tu Te
 *     + GH_PAT      : (Tuy chon) Fine-grained PAT chi cap quyen Issues: Read and write
 *                     tren duy nhat kho tuangemini/diamond-xai-2027-vault (co han su dung)
 *     + GH_REPO     : (Mac dinh) tuangemini/diamond-xai-2027-vault
 *     + SHEET_ID    : (Tuy chon) ID Google Sheet neu khong gan truc tiep trong Sheet
 *
 * Luu y Deploy: Execute as: Me | Who has access: Anyone | Luon chon "New version" khi sua code.
 */

var TAB_NAME = 'Yeu_Cau_kc2027';
var DEFAULT_GH_REPO = 'tuangemini/diamond-xai-2027-vault';

function doGet(e) {
  try {
    var p = (e && e.parameter) ? e.parameter : {};
    var action = String(p.action || 'submit').trim().toLowerCase();

    if (action === 'lookup') {
      return handleLookup_(String(p.code || '').trim().toUpperCase());
    }
    return handleSubmit_(p);
  } catch (err) {
    return jsonResponse_({ ok: false, error: String(err) });
  }
}

function handleSubmit_(p) {
  var props = PropertiesService.getScriptProperties();
  var nowStr = Utilities.formatDate(new Date(), 'Asia/Ho_Chi_Minh', 'yyyy-MM-dd HH:mm:ss');
  var code = String(p.code || '').trim().toUpperCase();
  if (!/^YC-[A-Z0-9-]+$/.test(code)) {
    code = 'YC-' + String(Math.floor(1000 + Math.random() * 9000));
  }

  var loai = String(p.loai || 'app-moi').trim();
  var appLienQuan = String(p.app_lien_quan || 'ung-dung-moi').trim();
  var moTa = String(p.mo_ta || '').trim();
  var moiTruong = String(p.moi_truong || 'WEB_INSTANT').trim();
  var hoTen = String(p.ho_ten || 'Hoc vien an danh').trim();
  var lienHe = String(p.lien_he || '').trim();
  var nguon = String(p.nguon || 'kc2027.life').trim();

  var alias = 'HocVien-' + code.replace(/[^0-9A-Z]/g, '').slice(-4);
  var trangThai = 'cho-duyet';

  // (a) Ghi dong moi vao Google Sheets tab Yeu_Cau_kc2027 (chi luu PII o day)
  var sheet = getOrCreateSheet_(props);
  sheet.appendRow([
    nowStr,
    code,
    loai,
    appLienQuan,
    moiTruong,
    moTa,
    hoTen,
    lienHe,
    alias,
    trangThai,
    '',
    nguon
  ]);

  // (b) Ban tin bao tuc thi ve Telegram @TuanTuTe_AI_bot kem tien to [KC2027.LIFE • YC-XXXX]
  var tgToken = props.getProperty('TG_TOKEN') || '';
  var tgChatId = props.getProperty('TG_CHAT_ID') || '';
  var tgSent = false;
  if (tgToken && tgChatId) {
    var tgText =
      '[KC2027.LIFE • ' + code + ']\n' +
      'Loại: ' + loai + '\n' +
      'Ứng dụng: ' + appLienQuan + '\n' +
      'Môi trường: ' + moiTruong + '\n' +
      'Học viên: ' + hoTen + ' (' + lienHe + ')\n' +
      'Nội dung: ' + moTa + '\n' +
      'Nguồn: ' + nguon + ' | Lúc: ' + nowStr;
    tgSent = sendTelegram_(tgToken, tgChatId, tgText);
  }

  // (c) Tao GitHub Issue an danh (da loc sach SDT/Email/PII) tai kho Private neu co GH_PAT
  var ghPat = props.getProperty('GH_PAT') || '';
  var ghRepo = props.getProperty('GH_REPO') || DEFAULT_GH_REPO;
  var issueUrl = '';
  if (ghPat && loai !== 'hoi-dap-nhanh') {
    issueUrl = createAnonymizedGithubIssue_(ghPat, ghRepo, {
      code: code,
      alias: alias,
      loai: loai,
      appLienQuan: appLienQuan,
      moiTruong: moiTruong,
      moTaSach: stripPii_(moTa),
      nowStr: nowStr
    });
    if (issueUrl) {
      var lastRow = sheet.getLastRow();
      sheet.getRange(lastRow, 11).setValue(issueUrl);
    }
  }

  return jsonResponse_({
    ok: true,
    code: code,
    trang_thai: trangThai,
    telegram_sent: tgSent,
    github_issue_created: Boolean(issueUrl)
  });
}

function handleLookup_(code) {
  if (!code) {
    return jsonResponse_({ ok: false, found: false, message: 'Thieu ma YC-XXXX' });
  }
  var props = PropertiesService.getScriptProperties();
  var sheet = getOrCreateSheet_(props);
  var rows = sheet.getDataRange().getValues();
  for (var i = rows.length - 1; i >= 1; i--) {
    if (String(rows[i][1] || '').trim().toUpperCase() === code) {
      // Tuyet doi KHONG tra ve cot 6 (hoTen) va cot 7 (lienHe) de bao ve PII
      return jsonResponse_({
        ok: true,
        found: true,
        code: code,
        cap_nhat: String(rows[i][0] || ''),
        loai: String(rows[i][2] || ''),
        app_lien_quan: String(rows[i][3] || ''),
        moi_truong: String(rows[i][4] || ''),
        trang_thai: String(rows[i][9] || 'cho-duyet')
      });
    }
  }
  return jsonResponse_({ ok: true, found: false, code: code });
}

function stripPii_(text) {
  var s = String(text || '');
  // Loc email
  s = s.replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '[DA-AN-EMAIL]');
  // Loc so dien thoai Viet Nam / quoc te (9-12 chu so)
  s = s.replace(/(?:\+?84|0)[\s.\-]*\d(?:[\s.\-]*\d){7,10}/g, '[DA-AN-SDT]');
  // Loc handle Telegram/Zalo ca nhan neu co
  s = s.replace(/@[A-Za-z0-9_]{4,}/g, '[DA-AN-TAI-KHOAN]');
  return s;
}

function sendTelegram_(token, chatId, text) {
  var url = 'https://api.telegram.org/bot' + token + '/sendMessage';
  var payload = {
    chat_id: chatId,
    text: text,
    disable_web_page_preview: true
  };
  var resp = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  });
  return resp.getResponseCode() >= 200 && resp.getResponseCode() < 300;
}

function createAnonymizedGithubIssue_(pat, repo, info) {
  var labelMap = {
    'app-moi': 'loai:app-moi',
    'nang-cap': 'loai:nang-cap',
    'sua-loi': 'loai:sua-loi'
  };
  var labels = ['cho-duyet', labelMap[info.loai] || 'loai:app-moi'];

  var body =
    '## Phiếu Yêu Cầu Kỹ Thuật (Đã Lọc Sạch PII)\n\n' +
    '- **Mã yêu cầu:** `' + info.code + '`\n' +
    '- **Biệt danh ẩn danh:** `' + info.alias + '`\n' +
    '- **Loại yêu cầu:** `' + info.loai + '`\n' +
    '- **Ứng dụng liên quan:** `' + info.appLienQuan + '`\n' +
    '- **Môi trường chạy:** `' + info.moiTruong + '`\n' +
    '- **Thời điểm ghi nhận:** `' + info.nowStr + '`\n\n' +
    '### Mô tả nhu cầu kỹ thuật\n' +
    info.moTaSach + '\n\n' +
    '---\n' +
    '> *Chỉ khi Chủ hệ thống gắn nhãn `da-duyet-ai`, Google Antigravity mới kéo về hàng đợi `hang-doi-ai/` và mở Pull Request kiểm chứng an toàn.*';

  var url = 'https://api.github.com/repos/' + repo + '/issues';
  var resp = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      'Authorization': 'Bearer ' + pat,
      'Accept': 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({
      title: '[' + info.code + '] ' + info.loai + ' — ' + info.appLienQuan,
      body: body,
      labels: labels
    }),
    muteHttpExceptions: true
  });
  if (resp.getResponseCode() >= 200 && resp.getResponseCode() < 300) {
    var data = JSON.parse(resp.getContentText());
    return data.html_url || '';
  }
  return '';
}

function getOrCreateSheet_(props) {
  var sheetId = props.getProperty('SHEET_ID') || '';
  var ss = sheetId ? SpreadsheetApp.openById(sheetId) : SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(TAB_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(TAB_NAME);
    sheet.appendRow([
      'Thoi_Gian', 'Ma_YC', 'Loai', 'App_Lien_Quan', 'Moi_Truong',
      'Mo_Ta', 'Ho_Ten_PII', 'Lien_He_PII', 'Biet_Danh_An_Danh',
      'Trang_Thai', 'GitHub_Issue_URL', 'Nguon'
    ]);
  }
  return sheet;
}

function jsonResponse_(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
