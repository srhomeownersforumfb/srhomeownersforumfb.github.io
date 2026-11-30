// SROA Transcript Search Log - Google Apps Script web app (v1.0.0)
// Bound to the "SROA Transcript Search Log" Google Sheet. Appends one row per search.
function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    var q = String(d.q || '').slice(0, 200);
    if (q.length < 3) return ContentService.createTextOutput('skip');
    var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    sh.appendRow([
      Utilities.formatDate(new Date(), 'America/Los_Angeles', 'yyyy-MM-dd HH:mm:ss'),
      q, String(d.y || 'All'), Number(d.n) || 0, Number(d.m) || 0
    ]);
  } catch (err) {}
  return ContentService.createTextOutput('ok');
}
