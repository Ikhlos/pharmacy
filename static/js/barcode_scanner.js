// static/js/barcode_scanner.js

class BarcodeScanner {
    /**
     * Ishlatish:
     * const scanner = new BarcodeScanner(callback, options)
     * scanner.start()
     * scanner.stop()
     */
    constructor(callback, options = {}) {
        this.callback = callback
        this.options = {
            min_uzunlik: options.min_uzunlik || 3,   // minimal barkod uzunligi
            timeout: options.timeout || 50,           // ms — scanner tez yozadi
            prefix: options.prefix || null,           // ba'zi scannerlar prefix yuboradi
            suffix: options.suffix || 'Enter',        // ko'pchilik Enter bilan tugaydi
        }

        this.bufer = ''
        this.timer = null
        this.oxirgi_vaqt = 0
        this.aktiv = false

        this._handler = this._keyHandler.bind(this)
    }

    start() {
        document.addEventListener('keydown', this._handler)
        this.aktiv = true
        console.log('BarcodeScanner: ishga tushdi')
    }

    stop() {
        document.removeEventListener('keydown', this._handler)
        this.aktiv = false
        this.bufer = ''
        console.log('BarcodeScanner: to\'xtatildi')
    }

    _keyHandler(e) {
        // Input yoki textarea ga fokus bo'lsa — o'tkazib yuborish
        const tag = document.activeElement.tagName
        if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') {
            return
        }

        const hozir = Date.now()
        const farq = hozir - this.oxirgi_vaqt
        this.oxirgi_vaqt = hozir

        // Scanner klaviaturadan tezroq yozadi (odatda <50ms oraliq)
        // Agar oraliq katta bo'lsa — yangi scan boshlandi
        if (farq > 300) {
            this.bufer = ''
        }

        // Enter — scan tugadi
        if (e.key === 'Enter') {
            if (this.bufer.length >= this.options.min_uzunlik) {
                const kod = this.bufer.trim()
                this.bufer = ''
                clearTimeout(this.timer)
                this.callback(kod)
                e.preventDefault()
            }
            return
        }

        // Bosib bo'lmaydigan tugmalar — o'tkazish
        if (e.key.length > 1) return

        this.bufer += e.key

        // Timer — Enter kelmasa ham avtomatik trigger
        clearTimeout(this.timer)
        this.timer = setTimeout(() => {
            if (this.bufer.length >= this.options.min_uzunlik) {
                const kod = this.bufer.trim()
                this.bufer = ''
                this.callback(kod)
            } else {
                this.bufer = ''
            }
        }, this.options.timeout * 3)
    }
}