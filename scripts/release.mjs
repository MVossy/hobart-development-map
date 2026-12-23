// Cuts a release: bumps the version, tags it and pushes. GitHub Actions then builds the installers.
//   npm run release            -> patch bump (0.1.0 -> 0.1.1)
//   npm run release -- minor   -> minor bump
//   npm run release -- 1.2.3   -> exact version
import { execSync } from "node:child_process";

const run = (cmd, opts = {}) => execSync(cmd, { stdio: "inherit", ...opts });
const out = (cmd) => execSync(cmd, { encoding: "utf8" }).trim();
const bump = process.argv[2] || "patch";

if (out("git status --porcelain")) { console.error("Commit or stash your changes first; the working tree is not clean."); process.exit(1); }
const branch = out("git rev-parse --abbrev-ref HEAD");
if (branch !== "main") { console.error(`Releases are cut from main; you are on ${branch}.`); process.exit(1); }
run("git pull --ff-only");
run("npm test");
run(`npm version ${bump} -m "Release v%s"`);
run("git push --follow-tags");
console.log("\nTag pushed. Watch the Release workflow under the repository's Actions tab; installers appear on the Releases page when it finishes.");
