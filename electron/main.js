// Desktop wrapper: shows the single-file app in its own window.
const { app, BrowserWindow, shell, Menu, ipcMain, net } = require("electron");
const path = require("path");
const developmentready = require("./sources/developmentready");
const list = require("./sources/list");

const isWeb = (url) => /^https?:\/\//i.test(url);

function createWindow() {
  const win = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 900,
    minHeight: 600,
    title: "Hobart Development Sites",
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, preload: path.join(__dirname, "preload.js") },
  });
  win.loadFile(path.join(__dirname, "..", "dist", "Hobart-Development-Map.html"));

  // Feasibility statements open as in-app windows; listing and map links open in the default browser.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith("blob:")) {
      return { action: "allow", overrideBrowserWindowOptions: { width: 920, height: 1000, title: "Feasibility statement", autoHideMenuBar: true,
        webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true } } };
    }
    if (isWeb(url)) shell.openExternal(url);
    return { action: "deny" };
  });
  win.webContents.on("will-navigate", (event, url) => {
    if (url.startsWith("file:") || url.startsWith("blob:")) return;
    event.preventDefault();
    if (isWeb(url)) shell.openExternal(url);
  });
}

// --- "Get latest listings": the page asks, the main process fetches -------------------------------
async function fetchOk(url) {
  const host = new URL(url).hostname;
  let res;
  try { res = await net.fetch(url, { headers: { Accept: "text/html,application/json" } }); }
  catch (err) { throw new Error(`Could not reach ${host}. Check the internet connection and try again.`); }
  if (!res.ok) throw new Error(`${host} refused the request (status ${res.status}). Nothing was changed.`);
  return res;
}
const fromApp = (event) => event.senderFrame && event.senderFrame.url.startsWith("file:");

ipcMain.handle("fetch-listings", async (event) => {
  if (!fromApp(event)) throw new Error("not allowed");
  return developmentready.fetchAll(async (url) => (await fetchOk(url)).text());
});
ipcMain.handle("lookup-parcel", async (event, query) => {
  if (!fromApp(event)) throw new Error("not allowed");
  const q = { street: String((query && query.street) || "").slice(0, 200), suburb: String((query && query.suburb) || "").slice(0, 80) };
  return list.lookup(async (url) => (await fetchOk(url)).json(), q);
});

app.whenReady().then(() => {
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: "File", submenu: [{ role: "quit" }] },
    { label: "View", submenu: [{ role: "reload" }, { role: "resetZoom" }, { role: "zoomIn" }, { role: "zoomOut" }, { type: "separator" }, { role: "togglefullscreen" }] },
  ]));
  createWindow();
  app.on("activate", () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on("window-all-closed", () => { if (process.platform !== "darwin") app.quit(); });
