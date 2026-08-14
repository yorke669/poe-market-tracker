const mydate=new Date()
const vararr=[{id:"LocalVersion",link:'./manifest.json'},{id:"OnlineVersion",link:'https://gitee.com/a643226422/poe1/raw/master/manifest.json'},]
localStorage.versionoldmin = localStorage.versionoldmin || 0
let min=mydate.getTime()/1000/60
vararr.forEach(async (verojb)=> {
    if (Math.round(min-localStorage.versionoldmin)>5){
        document.getElementById(verojb.id).innerText="正在获取版本..."
        await fetch(verojb.link,{cache:"no-cache"}).then(res=>res.json()).then(data=>{
            localStorage[verojb.id] = data.version
            if (verojb.id=='OnlineVersion'){chrome.storage.local.set({skip:!!data.skip})}
        })
        localStorage.versionoldmin = min
    }
    document.getElementById(verojb.id).innerText=localStorage[verojb.id] || "获取版本失败"
})

const $ = (selector) => document.querySelector(selector)
const classList = (arrDOM) => {
    return {
        add (className) {
      arrDOM.forEach((element) => !!element && element.classList.add(className))
            return this
        },
        remove (className) {
      arrDOM.forEach((element) => !!element && element.classList.remove(className))
            return this
        }
    }
}

const zhCnBtn = $('#zhCnBtn')
const statusArea = $('#status')
const clearCacheBtn = $('#clearCache')
const langText = $('#langText')
// const uiZhUsBtn = $('#uiZhUsBtn')
// const uiZhBtn = $('#uiZhBtn')
// const uiUsBtn = $('#uiUsBtn')
const localselectText = $('#localselectText')
const inter = $('#inter')
const rest = $('#rest')
const opens = $('#opens')

const prompt = $('#prompt')
const prompttext = $('#prompttext')
const promptbtn = $('#promptbtn')


zhCnBtn.addEventListener('click', () => { 
    chrome.storage.local.set({status: 'progress', language: "zh_cn"})
})

clearCacheBtn.addEventListener('click', () => {
    chrome.storage.local.get('skip',({skip})=>{
        chrome.storage.local.clear()
        location.reload()
        chrome.storage.local.set({skip:skip,updated: +new Date()})
        checkStatus()
    })
})
promptbtn.addEventListener('click', () => {
    chrome.storage.local.remove("backupconnect")
})

chrome.storage.onChanged.addListener((changes) => {
    for (let key in changes) {
        if (key=='backupconnect'){
            checkStatus()
        }else if (!!~['status', 'language','datatype','skip'].indexOf(key)) {
            checkStatus()
        }
    }
})

let checkStatus = () => {
    classList([zhCnBtn]).add('disabled')
    statusArea.classList.add('loading')
    chrome.storage.local.get(['status', 'language','backupconnect','datatype'], ({ status, language,backupconnect,datatype }) => {
        if (!!language === false) {
            chrome.storage.local.set({
                status: 'done',
                language: 'us',
            })
        }else if (status === 'done') {
            statusArea.classList.remove('loading')
            classList([zhCnBtn]).remove('disabled')
            if (language === 'us' && langText.innerText != 'us') {
                langText.innerText = 'us'
                checkStatus()
            } else if (language === 'zh_cn' && (langText.innerText != language || localselectText.innerText != datatype)) {
                langText.innerText = language
                localselectText.innerText = datatype
                checkStatus()
            }
        }
        let Hiddencontrols =(arr,str)=>{
            arr.forEach((v)=>{
                $('#' + v).style.display=str
            })
        } 
        Hiddencontrols(['opens'],language == 'zh_cn' ? 'none' : "")
        Hiddencontrols(['rest'],language != 'zh_cn' ? 'none' : "")//'inter',
        Hiddencontrols(['prompt'],backupconnect ? '' : "none")
        if (backupconnect){prompttext.innerText= backupconnect}
    })
}

checkStatus()











