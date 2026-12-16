function resolveSiteBasePath() {
    return document.getElementById('site-sidebar')?.dataset.basePath || '.';
}

function resolveAssetUrl(path) {
    if (/^(https?:\/\/|mailto:|#)/.test(path)) return path;
    return `${resolveSiteBasePath().replace(/\/$/, '')}/${path}`.replace(/\/\.\//g, '/');
}

function createSidebarSection(title, content) {
    const section = document.createElement('section');
    section.className = 'sidebar-panel';
    const heading = document.createElement('h2');
    heading.className = 'sidebar-title';
    heading.textContent = title;
    section.append(heading, content);
    return section;
}

function createLinkList(items) {
    const list = document.createElement('ul');
    list.className = 'sidebar-links';
    items.forEach((item) => {
        const li = document.createElement('li');
        const link = document.createElement('a');
        link.href = resolveAssetUrl(item.url);
        link.textContent = item.label;
        if (/^https?:\/\//.test(item.url)) {
            link.target = '_blank';
            link.rel = 'noreferrer';
        }
        li.appendChild(link);
        list.appendChild(li);
    });
    return list;
}

function renderSidebar(data) {
    const mount = document.getElementById('site-sidebar');
    if (!mount) return;
    mount.className = 'sidebar-menu';

    const profile = document.createElement('section');
    profile.className = 'sidebar-panel sidebar-profile';
    const kicker = document.createElement('p');
    kicker.className = 'sidebar-kicker';
    kicker.textContent = 'Profile';
    const name = document.createElement('h2');
    name.className = 'sidebar-name';
    name.textContent = data.profile.name;
    const title = document.createElement('p');
    title.textContent = data.profile.title;
    const location = document.createElement('p');
    location.textContent = data.profile.location;
    profile.append(kicker, name, title, location);
    mount.appendChild(profile);

    const contact = document.createElement('div');
    const message = document.createElement('p');
    message.textContent = data.contact.message;
    const email = document.createElement('p');
    const emailLink = document.createElement('a');
    emailLink.href = `mailto:${data.contact.email}`;
    emailLink.textContent = data.contact.email;
    email.appendChild(emailLink);
    contact.append(message, email);
    mount.appendChild(createSidebarSection(data.contact.title, contact));
    mount.appendChild(createSidebarSection(data.links.title, createLinkList(data.links.items)));
    mount.appendChild(createSidebarSection(data.pages.title, createLinkList(data.pages.items)));
}

async function loadSidebarData() {
    const response = await fetch(`${resolveSiteBasePath().replace(/\/$/, '')}/about.json`);
    if (!response.ok) throw new Error('Failed to load about.json');
    return response.json();
}

loadSidebarData().then(renderSidebar).catch((error) => console.error('Failed to load sidebar data', error));
