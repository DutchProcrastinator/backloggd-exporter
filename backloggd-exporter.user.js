// ==UserScript==
// @name         Backloggd - Export Backlog
// @namespace    https://github.com/DutchProcrastinator/backloggd-exporter
// @version      0.1.0
// @license      GPL-3.0-or-later
// @description  Adds an "Export backlog" button to a Backloggd backlog page that saves every game on it to a JSON file.
// @match        https://backloggd.com/*
// @match        https://www.backloggd.com/*
// @grant        none
// @noframes
// @updateURL    https://raw.githubusercontent.com/DutchProcrastinator/backloggd-exporter/main/backloggd-exporter.user.js
// @downloadURL  https://raw.githubusercontent.com/DutchProcrastinator/backloggd-exporter/main/backloggd-exporter.user.js
// ==/UserScript==

(function () {
    'use strict';

    const DELAY_MS = 1500; // pause between pages
    const MAX_PAGES = 200; // safety stop
    const BUTTON_ID = 'tm-backloggd-export';
    const LABEL = 'Export backlog';
    // #user_games is the current container, the other one is from before Backloggd 1.18.
    // [game_id] leaves out the empty placeholder cards.
    const CARDS = ['#user_games', '#user-games-library-container']
        .map((box) => `${box} .card.game-cover[game_id]`)
        .join(', ');

    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

    /** The user whose backlog page this is, or null on any other page. */
    function backlogUser() {
        const path = decodeURIComponent(location.pathname);
        const found = path.match(/^\/u\/([^/]+)\/(?:backlog\/?$|games\/.*type:backlog(?:\/|$))/);
        return found ? found[1] : null;
    }

    function parsePage(doc) {
        const games = [...doc.querySelectorAll(CARDS)].map((card) => {
            const href = card.querySelector('a[href*="/games/"]')?.getAttribute('href') ?? '';
            return {
                id: Number(card.getAttribute('game_id')),
                name:
                    card.querySelector('.game-text-centered')?.textContent.trim() ||
                    card.querySelector('img.card-img')?.getAttribute('alt')?.trim() ||
                    '',
                slug: href.match(/\/games\/([^/?#]+)/)?.[1] ?? '',
            };
        });
        let total = null;
        for (const el of doc.querySelectorAll('.subtitle-text')) {
            const found = el.textContent.match(/([\d,]+)\s+games?\b/i);
            if (found) {
                total = Number(found[1].replace(/,/g, ''));
                break;
            }
        }
        return { games, total };
    }

    async function fetchPage(user, page) {
        const url = `/u/${encodeURIComponent(user)}/backlog/?page=${page}`;
        const reply = await fetch(url, { credentials: 'same-origin' });
        if (!reply.ok) throw new Error(`page ${page} gave HTTP ${reply.status}`);
        const doc = new DOMParser().parseFromString(await reply.text(), 'text/html');
        // The site's bot check. It is never worked around: the user's own browser passes it on reload.
        if (doc.querySelector('#anubis_challenge')) {
            throw new Error('Backloggd wants to check your browser. Reload this page, then try again');
        }
        return parsePage(doc);
    }

    /** Read pages until the stated total is reached, or a page brings nothing new. */
    async function collect(user, onProgress) {
        const found = new Map();
        let total = null;
        for (let page = 1; page <= MAX_PAGES; page++) {
            if (page > 1) await sleep(DELAY_MS);
            const result = await fetchPage(user, page);
            total = total ?? result.total;
            const before = found.size;
            for (const game of result.games) found.set(game.id, game);
            onProgress(found.size, total);
            if (found.size === before) break; // past the end: empty, or the last page again
            if (total !== null && found.size >= total) break;
        }
        return { games: [...found.values()], total };
    }

    function download(name, data) {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(
            new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }),
        );
        link.download = name;
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
    }

    async function run(button) {
        const user = backlogUser();
        if (!user) return;
        button.disabled = true;
        try {
            const { games, total } = await collect(user, (n, of) => {
                button.textContent = `Reading… ${n}${of === null ? '' : ` of ${of}`}`;
            });
            if (!games.length) throw new Error('No games found on this page');
            const exportedAt = new Date().toISOString();
            download(`backloggd-backlog-${user}-${exportedAt.slice(0, 10)}.json`, {
                format: 1,
                kind: 'backlog',
                user,
                exportedAt,
                total,
                games,
            });
            const short = total !== null && games.length < total;
            button.textContent = short
                ? `Saved only ${games.length} of ${total} games`
                : `Saved ${games.length} games`;
        } catch (error) {
            console.error('[backloggd-exporter]', error);
            button.textContent = LABEL;
            alert(`Export stopped: ${error.message}.`);
        } finally {
            button.disabled = false;
        }
    }

    function showButton() {
        const existing = document.getElementById(BUTTON_ID);
        if (!backlogUser()) {
            existing?.remove();
            return;
        }
        if (existing) return;
        const button = document.createElement('button');
        button.id = BUTTON_ID;
        button.type = 'button';
        button.textContent = LABEL;
        button.style.cssText =
            'position:fixed;right:16px;bottom:16px;z-index:9999;padding:10px 16px;border:0;' +
            'border-radius:6px;background:#ea377a;color:#fff;font:600 14px sans-serif;cursor:pointer';
        button.addEventListener('click', () => run(button));
        document.body.append(button);
    }

    showButton();
    document.addEventListener('turbo:load', showButton); // the site swaps pages without reloading
})();
