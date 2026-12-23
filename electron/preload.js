// The only bridge between the page and the desktop shell. The page cannot read other websites itself,
// so these two calls ask the main process to do it.
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("desktop", {
  isDesktop: true,
  fetchListings: () => ipcRenderer.invoke("fetch-listings"),
  lookupParcel: (query) => ipcRenderer.invoke("lookup-parcel", query),
});
