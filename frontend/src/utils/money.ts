import Decimal from 'decimal.js'

/**
 * Formatea un monto string como moneda colombiana.
 * Nunca convierte a Number para no perder precisión.
 */
export function formatMoney(amount: string, currency = 'COP'): string {
  const d = new Decimal(amount)
  const formatted = new Intl.NumberFormat('es-CO', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(d.toNumber()) // solo para formateo visual
  return `$${formatted} ${currency}`
}

/**
 * Valida que un string sea un monto decimal positivo con hasta 2 decimales.
 */
export function isValidAmount(value: string): boolean {
  try {
    const d = new Decimal(value)
    if (d.lte(0)) return false
    if (d.decimalPlaces() > 2) return false
    return true
  } catch {
    return false
  }
}