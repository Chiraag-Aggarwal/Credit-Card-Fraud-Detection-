import { usePreferences } from '../context/PreferencesContext'

export default function PaymentAvailabilityNotice({ status, checking, hasError, onRetry }) {
  const { t } = usePreferences()

  if (checking || !status?.enabled) {
    const message = checking
      ? t('Checking payment availability…', 'भुगतान की उपलब्धता जाँची जा रही है…')
      : hasError
        ? t('Payment availability could not be checked. Please retry.', 'भुगतान की उपलब्धता जाँची नहीं जा सकी। फिर कोशिश करें।')
        : t('Payments are unavailable. Checkout will open after payment setup is complete.', 'भुगतान अभी उपलब्ध नहीं है। भुगतान की व्यवस्था पूरी होने पर चेकआउट खुलेगा।')

    return (
      <>
        <div aria-live="polite" className="notice notice-warning flex flex-wrap items-center justify-between gap-3" role="status">
          <p className="text-sm">{message}</p>
          {!checking && (
            <button className="ui-button" onClick={onRetry} type="button">
              {t('Check again', 'फिर जाँचें')}
            </button>
          )}
        </div>
        {status?.enabled && status.provider === 'mock' && <MockPaymentNotice t={t} />}
      </>
    )
  }

  return status.provider === 'mock' ? <MockPaymentNotice t={t} /> : null
}

function MockPaymentNotice({ t }) {
  return (
    <p className="notice notice-warning text-sm" role="note">
      {t('Mock checkout is active. Successful mock payments are saved as simulated records for review; no money is charged.', 'नमूना चेकआउट चालू है। सफल नमूना भुगतान समीक्षा के लिए सहेजे जाते हैं; पैसे नहीं कटते।')}
    </p>
  )
}
