function doGet(e) {
  try {
    // Open sheet by NAME (important)
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sheet = ss.getSheetByName("Sheet1");

    if (!sheet) {
      return ContentService
        .createTextOutput("ERROR: Sheet not found")
        .setMimeType(ContentService.MimeType.TEXT);
    }

    // Read parameters from Python
    var date = e.parameter.date || "";
    var time = e.parameter.time || "";
    var qrId = e.parameter.qr || "";
    var bookName = e.parameter.book || "";
    var action = e.parameter.action || "";

    // Append row EXACTLY in your column order
    sheet.appendRow([
      date,
      time,
      qrId,
      bookName,
      action
    ]);

    return ContentService
      .createTextOutput("SUCCESS")
      .setMimeType(ContentService.MimeType.TEXT);

  } catch (err) {
    return ContentService
      .createTextOutput("ERROR: " + err.message)
      .setMimeType(ContentService.MimeType.TEXT);
  }
}
