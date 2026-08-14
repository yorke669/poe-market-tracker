chrome.storage.local.get(['language','updated'], ({ language, updated }) => {
    if (language === 'zh_cn') {
        if (!localStorage['lscache-tradeitems']){
            return chrome.storage.local.set({language:'us'})
        }
        addScript()

    }
    let localUpdated = localStorage['local-updated'] || 0
    if (+updated > +localUpdated) {
        if (language === 'zh_cn') {
            chrome.storage.local.get(['translation'], ({ translation }) => {
                localStorage['lscache-tradeitems'] = JSON.stringify(translation.items.result)
                localStorage['lscache-tradestats'] = JSON.stringify(translation.stats.result)
                localStorage['lscache-tradedata'] = JSON.stringify(translation.static.result)
                localStorage['lscache-tradefilters'] = JSON.stringify(translation.filters.result)
            })
            localStorage.removeItem('lscache-tradeitems-cacheexpiration')
            localStorage.removeItem('lscache-tradestats-cacheexpiration')
            localStorage.removeItem('lscache-tradedata-cacheexpiration')
            localStorage.removeItem('lscache-tradefilters-cacheexpiration')
            translation = null
        }else{
            localStorage.removeItem('lscache-tradeitems')
            localStorage.removeItem('lscache-tradestats')
            localStorage.removeItem('lscache-tradedata')
            localStorage.removeItem('lscache-tradefilters')
        }
        localStorage['local-updated'] = +new Date()
    }
})

let addScript = (scriptString) => {
    let s = document.createElement('script');
    s.src = chrome.runtime.getURL('js/interface.js');
    s.onload = function() {
        this.remove();
    };
    (document.head || document.documentElement).appendChild(s);
}