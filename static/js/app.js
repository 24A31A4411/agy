// Application State
let releaseUpdates = [];
let filteredUpdates = [];
let currentCategory = 'all';
let searchQuery = '';

// DOM Elements
const elements = {
    btnRefresh: document.getElementById('btn-refresh'),
    refreshIcon: document.getElementById('refresh-icon'),
    loadedCount: document.getElementById('loaded-count'),
    searchInput: document.getElementById('search-input'),
    searchClear: document.getElementById('search-clear'),
    categoryFilter: document.getElementById('category-filter'),
    activeFilters: document.getElementById('active-filters'),
    activeFiltersList: document.getElementById('active-filters-list'),
    clearAllFilters: document.getElementById('clear-all-filters'),
    loadingState: document.getElementById('loading-state'),
    errorState: document.getElementById('error-state'),
    errorMessage: document.getElementById('error-message'),
    btnRetry: document.getElementById('btn-retry'),
    emptyState: document.getElementById('empty-state'),
    releasesContainer: document.getElementById('releases-container'),
    
    // Modal Elements
    tweetModal: document.getElementById('tweet-modal'),
    btnCloseModal: document.getElementById('btn-close-modal'),
    previewCategory: document.getElementById('preview-category'),
    previewDate: document.getElementById('preview-date'),
    previewHtml: document.getElementById('preview-html'),
    tweetTextarea: document.getElementById('tweet-textarea'),
    charProgressCircle: document.getElementById('char-progress-circle'),
    charCountText: document.getElementById('char-count-text'),
    btnCopyTweet: document.getElementById('btn-copy-tweet'),
    btnSendTweet: document.getElementById('btn-send-tweet'),
    
    // Toast Element
    toast: document.getElementById('toast'),
    toastMessage: document.getElementById('toast-message')
};

// SVG Progress Ring Parameters
const CIRCUMFERENCE = 2 * Math.PI * 14; // ~87.96

// Initialize the Application
document.addEventListener('DOMContentLoaded', () => {
    // Set up SVG stroke
    elements.charProgressCircle.style.strokeDasharray = `${CIRCUMFERENCE} ${CIRCUMFERENCE}`;
    elements.charProgressCircle.style.strokeDashoffset = CIRCUMFERENCE;

    // Load Data
    fetchReleases();

    // Attach Event Listeners
    elements.btnRefresh.addEventListener('click', () => fetchReleases(true));
    elements.btnRetry.addEventListener('click', () => fetchReleases(true));
    
    elements.searchInput.addEventListener('input', handleSearchInput);
    elements.searchClear.addEventListener('click', clearSearch);
    elements.categoryFilter.addEventListener('change', handleCategoryFilter);
    elements.clearAllFilters.addEventListener('click', clearAllFilters);
    
    // Modal Events
    elements.btnCloseModal.addEventListener('click', closeComposeModal);
    elements.tweetModal.addEventListener('click', (e) => {
        if (e.target === elements.tweetModal) closeComposeModal();
    });
    elements.tweetTextarea.addEventListener('input', updateCharCount);
    elements.btnCopyTweet.addEventListener('click', copyTweetText);
    elements.btnSendTweet.addEventListener('click', sendTweet);
});

// Fetch Release Notes from Flask API
async function fetchReleases(isRefresh = false) {
    showState('loading');
    if (isRefresh) {
        elements.refreshIcon.classList.add('spinning');
        elements.btnRefresh.disabled = true;
    }

    try {
        const response = await fetch('/api/releases');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            releaseUpdates = data.updates;
            applyFiltersAndRender();
        } else {
            throw new Error(data.error || 'Server returned an error');
        }
    } catch (error) {
        console.error('Error fetching release notes:', error);
        elements.errorMessage.textContent = error.message || 'Unable to connect to the server.';
        showState('error');
    } finally {
        if (isRefresh) {
            elements.refreshIcon.classList.remove('spinning');
            elements.btnRefresh.disabled = false;
        }
    }
}

// Show/Hide App States (loading, error, empty, content)
function showState(state) {
    elements.loadingState.style.display = state === 'loading' ? 'flex' : 'none';
    elements.errorState.style.display = state === 'error' ? 'flex' : 'none';
    elements.emptyState.style.display = state === 'empty' ? 'flex' : 'none';
    elements.releasesContainer.style.display = state === 'content' ? 'grid' : 'none';
}

// Filter and Search Logic
function handleSearchInput(e) {
    searchQuery = e.target.value.toLowerCase().trim();
    elements.searchClear.style.display = searchQuery ? 'block' : 'none';
    applyFiltersAndRender();
}

function clearSearch() {
    elements.searchInput.value = '';
    searchQuery = '';
    elements.searchClear.style.display = 'none';
    applyFiltersAndRender();
}

function handleCategoryFilter(e) {
    currentCategory = e.target.value;
    applyFiltersAndRender();
}

function clearAllFilters() {
    elements.searchInput.value = '';
    searchQuery = '';
    elements.searchClear.style.display = 'none';
    
    elements.categoryFilter.value = 'all';
    currentCategory = 'all';
    
    applyFiltersAndRender();
}

function applyFiltersAndRender() {
    // 1. Filter by category
    filteredUpdates = releaseUpdates.filter(update => {
        if (currentCategory === 'all') return true;
        return update.category.toLowerCase() === currentCategory.toLowerCase();
    });

    // 2. Filter by search query
    if (searchQuery) {
        filteredUpdates = filteredUpdates.filter(update => {
            return (
                update.category.toLowerCase().includes(searchQuery) ||
                update.date.toLowerCase().includes(searchQuery) ||
                update.text.toLowerCase().includes(searchQuery)
            );
        });
    }

    // Update stats counter
    elements.loadedCount.textContent = filteredUpdates.length;

    // Update active filters bar
    updateActiveFiltersBar();

    // Render corresponding state
    if (releaseUpdates.length === 0) {
        showState('empty');
    } else if (filteredUpdates.length === 0) {
        showState('empty');
    } else {
        renderCards(filteredUpdates);
        showState('content');
    }
}

function updateActiveFiltersBar() {
    elements.activeFiltersList.innerHTML = '';
    let hasFilters = false;

    if (currentCategory !== 'all') {
        hasFilters = true;
        const tag = createFilterTag(`Category: ${currentCategory}`, () => {
            elements.categoryFilter.value = 'all';
            currentCategory = 'all';
            applyFiltersAndRender();
        });
        elements.activeFiltersList.appendChild(tag);
    }

    if (searchQuery) {
        hasFilters = true;
        const tag = createFilterTag(`Search: "${searchQuery}"`, () => {
            clearSearch();
        });
        elements.activeFiltersList.appendChild(tag);
    }

    elements.activeFilters.style.display = hasFilters ? 'flex' : 'none';
}

function createFilterTag(label, onRemove) {
    const tag = document.createElement('div');
    tag.className = 'active-filter-tag';
    
    const textSpan = document.createElement('span');
    textSpan.textContent = label;
    tag.appendChild(textSpan);
    
    const removeIcon = document.createElement('i');
    removeIcon.className = 'fa-solid fa-xmark';
    removeIcon.addEventListener('click', onRemove);
    tag.appendChild(removeIcon);
    
    return tag;
}

// Render release update cards
function renderCards(updates) {
    elements.releasesContainer.innerHTML = '';
    
    updates.forEach(update => {
        const card = document.createElement('article');
        const catClass = update.category.toLowerCase();
        card.className = `release-card category-${catClass}`;
        card.id = `card-${update.id}`;
        
        card.innerHTML = `
            <div>
                <div class="card-header">
                    <span class="category-badge cat-badge-${catClass}">${update.category}</span>
                    <span class="card-date">
                        <i class="fa-regular fa-calendar"></i>
                        <span>${update.date}</span>
                    </span>
                </div>
                <div class="card-content">
                    ${update.html}
                </div>
            </div>
            <div class="card-actions">
                <button class="btn btn-tweet-card" onclick="openComposeModal('${update.id}')" aria-label="Tweet this update">
                    <i class="fa-brands fa-x-twitter"></i>
                    <span>Tweet This</span>
                </button>
            </div>
        `;
        
        elements.releasesContainer.appendChild(card);
    });
}

// Tweet Composer Modal Logic
function openComposeModal(updateId) {
    const update = releaseUpdates.find(u => u.id === updateId);
    if (!update) return;

    // Set modal content
    const catClass = update.category.toLowerCase();
    elements.previewCategory.className = `category-badge cat-badge-${catClass}`;
    elements.previewCategory.textContent = update.category;
    elements.previewDate.textContent = update.date;
    elements.previewHtml.innerHTML = update.html;
    
    // Set Draft Tweet Text
    elements.tweetTextarea.value = update.tweet_draft;
    
    // Open Modal with Anim
    elements.tweetModal.style.display = 'flex';
    setTimeout(() => {
        elements.tweetModal.classList.add('active');
        elements.tweetTextarea.focus();
        updateCharCount();
    }, 10);
}

function closeComposeModal() {
    elements.tweetModal.classList.remove('active');
    setTimeout(() => {
        elements.tweetModal.style.display = 'none';
    }, 300);
}

// Character counting circular indicator
function updateCharCount() {
    const text = elements.tweetTextarea.value;
    const len = text.length;
    const maxChars = 280;
    const remaining = maxChars - len;
    
    elements.charCountText.textContent = remaining;
    
    // Adjust colors and circle fill
    const pct = Math.min(len / maxChars, 1.0);
    const offset = CIRCUMFERENCE - (pct * CIRCUMFERENCE);
    elements.charProgressCircle.style.strokeDashoffset = offset;

    // Styling updates based on lengths
    if (len >= maxChars) {
        elements.charProgressCircle.style.stroke = 'var(--error-red)';
        elements.charCountText.style.color = 'var(--error-red)';
        elements.btnSendTweet.disabled = false; // Twitter allows long posts (premium) but let's highlight warning
    } else if (remaining <= 20) {
        elements.charProgressCircle.style.stroke = 'var(--color-issue)';
        elements.charCountText.style.color = 'var(--color-issue)';
        elements.btnSendTweet.disabled = false;
    } else {
        elements.charProgressCircle.style.stroke = 'var(--accent-blue)';
        elements.charCountText.style.color = 'var(--text-secondary)';
        elements.btnSendTweet.disabled = false;
    }
}

// Clipboard Action
function copyTweetText() {
    const text = elements.tweetTextarea.value;
    navigator.clipboard.writeText(text)
        .then(() => {
            showToast('Draft copied to clipboard!');
        })
        .catch(err => {
            console.error('Could not copy text: ', err);
            showToast('Failed to copy. Please copy text manually.');
        });
}

// Open Twitter intent
function sendTweet() {
    const text = encodeURIComponent(elements.tweetTextarea.value);
    const twitterUrl = `https://twitter.com/intent/tweet?text=${text}`;
    window.open(twitterUrl, '_blank', 'noopener,noreferrer');
    closeComposeModal();
}

// Custom Toast popup
function showToast(message) {
    elements.toastMessage.textContent = message;
    elements.toast.style.display = 'flex';
    setTimeout(() => {
        elements.toast.classList.add('show');
    }, 10);

    setTimeout(() => {
        elements.toast.classList.remove('show');
        setTimeout(() => {
            elements.toast.style.display = 'none';
        }, 300);
    }, 3000);
}
