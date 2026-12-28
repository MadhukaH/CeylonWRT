'use strict';
const form = document.querySelector('form');
const statusLine = document.querySelector('[role=status]');
const button = form.querySelector('button');
if (window.top === window.self && location.protocol === 'https:') {
    statusLine.textContent = '';
    button.disabled = false;
}
form.onsubmit = async event => {
    event.preventDefault();
    const [first, second] = form.elements;
    if (!/^[ -~]{12,64}$/.test(first.value) || first.value !== second.value)
        return void (statusLine.textContent = 'Check the password format and confirmation.');
    button.disabled = true;
    try {
        const url = '/cgi-bin/enroll';
        const token = await fetch(url, { cache: 'no-store' });
        if (!token.ok) throw Error();
        const result = await fetch(url, { method: 'POST', headers: {'Content-Type':'application/octet-stream'},
            body: [await token.text(), first.value, second.value, ''].join('\n') });
        if (!result.ok || await result.text() !== 'saved') throw Error();
        form.reset();
        statusLine.textContent = 'Password saved. Opening router login...';
        setTimeout(() => location.replace('/cgi-bin/luci/'), 6000);
    } catch {
        statusLine.textContent = 'Could not confirm setup. Reload and check the router login.';
        button.disabled = false;
    }
};
