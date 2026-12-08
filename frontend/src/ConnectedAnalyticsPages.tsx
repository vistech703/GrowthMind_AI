import { useEffect, useState } from 'react'
import axios from 'axios'

const API = 'http://127.0.0.1:8000/api/v1'


type GrowthRecommendation = {
  title: string
  category: string
  priority: 'High' | 'Medium' | 'Low'
  insight: string
  supporting_data: {
    segment?: string
    customer_count?: number
    customer_percentage?: number
    average_revenue?: number
    average_frequency?: number
    average_recency_days?: number | null
    customers_with_cart_activity_without_purchase?: number
    total_cart_additions?: number
    campaign_count?: number
    total_campaign_budget?: number
    campaign_types?: Record<string, number>
  }
  recommended_action: string
  affected_customers: number
  historical_revenue: number
  estimated_opportunity: number | null
  opportunity_assumption: string
}

type RecommendationsResponse = {
  success: boolean
  analysis_reference_date: string
  total_customers_analyzed: number
  total_recommendations: number
  estimated_opportunity_note: string
  recommendations: GrowthRecommendation[]
}


type Props = {
  activePage: string
  onBack: () => void
}

type ForecastRow = {
  month: string
  forecast_revenue?: number
  predicted_revenue?: number
  revenue?: number
}

type SalesSummary = {
  status: string
  generated_at: string
  kpis: {
    total_customers: number
    total_transactions: number
    total_revenue: number
    historical_purchase_rate: number
    labeled_customers: number
  }
  monthly_revenue: { month: string; revenue: number }[]
  customer_tiers: { name: string; customers: number }[]
}
type CustomerSegment = {
  segment: string
  customer_count: number
  total_revenue: number
  average_revenue: number
  average_frequency: number
  average_review_score: number
  average_recency_days: number | null
  customer_percentage: number
}

type SegmentationResponse = {
  success: boolean
  reference_date: string
  total_customers: number
  total_segments: number
  segments: CustomerSegment[]
}



type CLVCustomer = {
  customer_id: number
  customer_tier: string | null
  country_code: string | null
  region: string | null
  total_orders: number
  total_spent: number
  average_order_value: number
  historical_clv: number
  first_purchase: string | null
  last_purchase: string | null
}

type CLVResponse = {
  status: string
  summary: {
    total_customers: number
    active_customers: number
    non_purchasing_customers: number
    total_orders: number
    total_revenue: number
    average_clv_all_customers: number
    average_clv_purchasing_customers: number
    average_order_value: number
    repeat_customers: number
    one_time_customers: number
  }
  total_filtered: number
  limit: number
  offset: number
  customers: CLVCustomer[]
}

type Customer360Response = {
  status: string
  customer: Record<string, any>
  purchase_summary: {
    total_orders: number
    total_spent: number
    average_order_value: number
    total_items: number
    latest_purchase: string | null
  }
  recent_transactions: {
    transaction_id: number | null
    transaction_timestamp: string | null
    order_value: number | null
    items_count: number | null
    payment_method: string | null
    shipping_speed: string | null
  }[]
}



type MarketingAnalyticsResponse = {
  status?: string
  generated_at?: string
  kpis?: {
    total_campaigns?: number
    total_budget?: number
    average_budget?: number
    campaign_types?: number
    target_regions?: number
    budget_records_missing?: number
  }
  campaign_type_summary?: Record<string, any>[]
  campaign_types_summary?: Record<string, any>[]
  by_type?: Record<string, any>[]
  region_summary?: Record<string, any>[]
  top_regions?: Record<string, any>[]
  campaigns?: Record<string, any>[]
  limitations?: string[]
  data_limitations?: string[]
}

type AgentActivityResponse = {
  status?: string
  generated_at?: string
  workflow_configured?: boolean
  execution_tracking_enabled?: boolean
  message?: string
  agents?: Record<string, any>[]
  events?: Record<string, any>[]
}

export default function ConnectedAnalyticsPages({ activePage, onBack }: Props) {
  const [data, setData] = useState<ForecastRow[]>([])
  const [sales, setSales] = useState<SalesSummary | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [churnResult, setChurnResult] = useState<unknown>(null)
  const [churnLoading, setChurnLoading] = useState(false)
  const [churnError, setChurnError] = useState('')
  const [customerId, setCustomerId] = useState("106636")
  const [customerData, setCustomerData] = useState<Customer360Response | null>(null)
  const [customerLoading, setCustomerLoading] = useState(false)
  const [customerError, setCustomerError] = useState("")
  const [clvData, setClvData] = useState<CLVResponse | null>(null)
  const [clvLoading, setClvLoading] = useState(false)
  const [clvError, setClvError] = useState('')
  const [clvSearch, setClvSearch] = useState('')
  const [clvQuery, setClvQuery] = useState('')


  const [marketing, setMarketing] =
  useState<MarketingAnalyticsResponse | null>(null)

  const [marketingError, setMarketingError] = useState("")

  const [agentActivity, setAgentActivity] =
  useState<AgentActivityResponse | null>(null)

  const [agentError, setAgentError] = useState("")
  const [workflowRunning, setWorkflowRunning] = useState(false)
  const [workflowMessage, setWorkflowMessage] = useState("")
  const [chatInput, setChatInput] = useState('')
  const [chatMessages, setChatMessages] = useState<
    { role: 'user' | 'assistant'; content: string }[]
  >([])
  const [chatLoading, setChatLoading] = useState(false)
  const [chatError, setChatError] = useState('')
  
  const [segmentation, setSegmentation] =
  useState<SegmentationResponse | null>(null)

  const [segmentLoading, setSegmentLoading] = useState(false)
  const [segmentError, setSegmentError] = useState('')
  const [segmentRefresh, setSegmentRefresh] = useState(0)

  const [recommendations, setRecommendations] =
  useState<RecommendationsResponse | null>(null)

  const [recommendationLoading, setRecommendationLoading] = useState(false)
  const [recommendationError, setRecommendationError] = useState('')
  const [recommendationRefresh, setRecommendationRefresh] = useState(0)
  const [simInputs, setSimInputs] = useState({
    customer_growth_pct: 10,
    retention_improvement_pct: 5,
    aov_increase_pct: 10,
  })
  const [simResult, setSimResult] = useState<any>(null)
  const [simLoading, setSimLoading] = useState(false)
  const [simError, setSimError] = useState('')
  const [reportLoading, setReportLoading] = useState(false)
  const [reportError, setReportError] = useState('')
  const [reportSuccess, setReportSuccess] = useState('')
  const [experience, setExperience] = useState<any>(null)
  const [experienceLoading, setExperienceLoading] = useState(false)
  const [experienceError, setExperienceError] = useState('')
  async function runSimulation() {
    setSimLoading(true)
    setSimError('')
    setSimResult(null)

    try {
      const response = await axios.post(`${API}/growth/simulate`, simInputs)
      setSimResult(response.data)
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setSimError(
          typeof err.response?.data?.detail === 'string'
            ? err.response.data.detail
            : err.message
        )
      } else {
        setSimError('Simulation run nahi ho paya.')
      }
    } finally {
      setSimLoading(false)
    }
  }
  async function downloadBusinessReport() {
  setReportLoading(true)
  setReportError('')
  setReportSuccess('')

  try {
    const response = await axios.get(`${API}/growth/report`, {
      responseType: 'blob',
    })

    const blob = new Blob([response.data], {
      type: 'application/pdf',
    })

    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = 'GrowthMind_Business_Report.pdf'

    document.body.appendChild(link)
    link.click()
    link.remove()

    window.URL.revokeObjectURL(url)

    setReportSuccess('Business report downloaded successfully.')
  } catch (err) {
    setReportError('Unable to download report. Please check backend server.')
  } finally {
    setReportLoading(false)
  }
}


  async function sendChatMessage(event: React.FormEvent<HTMLFormElement>) {
  event.preventDefault()

  const message = chatInput.trim()

  if (!message || chatLoading) return

  const updatedMessages = [
    ...chatMessages,
    { role: 'user' as const, content: message },
  ]

  setChatMessages(updatedMessages)
  setChatInput('')
  setChatLoading(true)
  setChatError('')

  try {
    const response = await axios.post(`${API}/chat/`, {
      message,
      history: chatMessages,
    })

    setChatMessages([
      ...updatedMessages,
      {
        role: 'assistant',
        content: response.data.message,
      },
    ])
  } catch (err: any) {
    setChatError(
      err.response?.data?.detail ||
      'Unable to connect to AI Growth Chat. Please try again.'
    )
  } finally {
    setChatLoading(false)
  }
}


useEffect(() => {
  if (activePage !== 'Customer Lifetime Value') return

  let cancelled = false

  async function loadCLV() {
    setClvLoading(true)
    setClvError('')

    try {
      const response = await axios.get<CLVResponse>(
        `${API}/clv/analytics`,
        {
          params: {
            limit: 50,
            offset: 0,
            search: clvQuery,
          },
        }
      )

      if (!cancelled) {
        setClvData(response.data)
      }
    } catch (err: any) {
      if (!cancelled) {
        setClvError(
          err.response?.data?.detail ||
          'Customer Lifetime Value data load nahi hua.'
        )
      }
    } finally {
      if (!cancelled) setClvLoading(false)
    }
  }

  loadCLV()

  return () => {
    cancelled = true
  }
}, [activePage, clvQuery])



  useEffect(() => {
    if (activePage !== 'Revenue Forecasting') return
    let cancelled = false
    setLoading(true)
    setError('')

    axios.get(`${API}/revenue/forecast`)
      .then(response => {
        if (cancelled) return
        const payload = response.data
        const rows = Array.isArray(payload)
          ? payload
          : payload.forecast ?? payload.data ?? payload.results ?? []
        setData(rows)
      })
      .catch(() => {
        if (!cancelled) setError('Forecast load nahi hua. Backend aur API check karein.')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => { cancelled = true }
  }, [activePage])

  useEffect(() => {
    if (activePage !== 'Sales Analytics') return
    let cancelled = false
    setLoading(true)
    setError('')

    axios.get(`${API}/sales/analytics`)
      .then(response => {
        if (!cancelled) setSales(response.data)
      })
      .catch(() => {
        if (!cancelled) setError('Sales data load nahi hua. Backend check karein.')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => { cancelled = true }
  }, [activePage])

  useEffect(() => {
    if (activePage !== "Marketing Intelligence") return

    let cancelled = false
    setLoading(true)
    setMarketingError("")
    setMarketing(null)

    axios.get<MarketingAnalyticsResponse>(`${API}/marketing/analytics`)
      .then(response => {
        if (!cancelled) setMarketing(response.data)
      })
      .catch(() => {
        if (!cancelled) {
          setMarketingError(
            "Marketing data load nahi hua. Backend API check karein."
          )
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [activePage])

  useEffect(() => {
    if (activePage !== "Agent Activity") return

    let cancelled = false
    setLoading(true)
    setAgentError("")
    setAgentActivity(null)

    axios.get<AgentActivityResponse>(`${API}/agents/activity`)
      .then(response => {
        if (!cancelled) setAgentActivity(response.data)
      })
      .catch(() => {
        if (!cancelled) {
          setAgentError(
            "Agent activity load nahi hui. Backend API check karein."
          )
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [activePage])

  useEffect(() => {
  if (activePage !== 'Customer Segmentation') return

  let cancelled = false

  async function loadSegmentation() {
    setSegmentLoading(true)
    setSegmentError('')

    try {
      const response = await axios.get<SegmentationResponse>(
        `${API}/growth/segments`,
        {
          params: {
            refresh: segmentRefresh > 0,
          },
        },
      )

      if (!cancelled) {
        setSegmentation(response.data)
      }
    } catch (err) {
      if (!cancelled) {
        setSegmentError(
          axios.isAxiosError(err)
            ? String(err.response?.data?.detail ?? 'Customer segmentation load nahi hui.')
            : 'Customer segmentation load nahi hui.',
        )
      }
    } finally {
      if (!cancelled) {
        setSegmentLoading(false)
      }
    }
  }

  void loadSegmentation()

  return () => {
    cancelled = true
  }
}, [activePage, segmentRefresh])


useEffect(() => {
  if (activePage !== 'AI Business Recommendations') return

  let cancelled = false

  async function loadRecommendations() {
    setRecommendationLoading(true)
    setRecommendationError('')

    try {
      const response = await axios.get<RecommendationsResponse>(
        `${API}/growth/recommendations`,
        { params: { refresh: recommendationRefresh > 0 } },
      )

      if (!cancelled) {
        setRecommendations(response.data)
      }
    } catch (err) {
      if (!cancelled) {
        setRecommendationError(
          axios.isAxiosError(err)
            ? String(
                err.response?.data?.detail ??
                  'AI Business Recommendations load nahi hui.',
              )
            : 'AI Business Recommendations load nahi hui.',
        )
      }
    } finally {
      if (!cancelled) {
        setRecommendationLoading(false)
      }
    }
  }

  void loadRecommendations()

  return () => {
    cancelled = true
  }
}, [activePage, recommendationRefresh])
useEffect(() => {
  if (activePage !== 'Customer Experience Analysis') return

  let cancelled = false

  async function loadExperience() {
    setExperienceLoading(true)
    setExperienceError('')
    setExperience(null)

    try {
      const response = await axios.get(
        `${API}/growth/customer-experience`
      )

      if (!cancelled) {
        setExperience(response.data)
      }
    } catch (err) {
      if (!cancelled) {
        setExperienceError(
          axios.isAxiosError(err)
            ? String(
                err.response?.data?.detail ??
                  'Customer Experience Analysis load nahi hui.'
              )
            : 'Customer Experience Analysis load nahi hui.'
        )
      }
    } finally {
      if (!cancelled) {
        setExperienceLoading(false)
      }
    }
  }

  void loadExperience()

  return () => {
    cancelled = true
  }
}, [activePage])


  async function searchCustomer(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const id = customerId.trim()

    if (!/^\d+$/.test(id)) {
      setCustomerError("Valid numeric Customer ID enter karein.")
      setCustomerData(null)
      return
    }

    setCustomerLoading(true)
    setCustomerError("")
    setCustomerData(null)

    try {
      const response = await axios.get<Customer360Response>(
        `${API}/customers/${encodeURIComponent(id)}`
      )
      setCustomerData(response.data)
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setCustomerError(
          err.response?.data?.detail || "Customer data load nahi hua."
        )
      } else {
        setCustomerError("Customer search complete nahi ho saki.")
      }
    } finally {
      setCustomerLoading(false)
    }
  }

  const displayValue = (value: unknown) =>
    value === null || value === undefined || value === ""
      ? "N/A"
      : String(value)

  const dateFormat = (value: string | null | undefined) => {
    if (!value) return "N/A"
    const date = new Date(value)
    return Number.isNaN(date.getTime())
      ? value
      : date.toLocaleDateString("en-IN", {
          day: "2-digit",
          month: "short",
          year: "numeric",
        })
  }

  async function predictChurn() {
    const id = customerId.trim()

    if (!id || !/^\d+$/.test(id)) {
      setChurnError('Please enter a valid numeric Customer ID.')
      setChurnResult(null)
      return
    }

    setChurnLoading(true)
    setChurnError('')
    setChurnResult(null)

    try {
      const response = await axios.post(
        `${API}/churn/customers/${encodeURIComponent(id)}/predict`
      )
      setChurnResult(response.data)
    } catch (err: any) {
      setChurnError(
        err.response?.data?.detail ||
        err.message ||
        'Churn prediction failed. Please try again.'
      )
    } finally {
      setChurnLoading(false)
    }
  }

  const currency = (value: number) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(value)

  const cardClass = 'rounded-xl border border-white/10 bg-[#0b1120] p-5'
  const labelClass = 'text-sm text-slate-400'

  return (
    <section className="rounded-xl border border-white/[0.07] bg-[#101625] p-6 sm:p-8">
      <h2 className="text-lg font-semibold text-white">{activePage}</h2>
      <p className="mt-2 text-xs leading-6 text-slate-400">
        GrowthMind AI analytics · connected to backend CSV data
      </p>

      {loading && <p className="mt-5 text-sm text-slate-300">Loading data...</p>}


      {activePage === "Customer 360" && (
        <div className="mt-6 space-y-6">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
  <div>
    <h3 className="font-semibold text-white">
      GrowthMind AI Workflow
    </h3>
    <p className="mt-1 text-sm text-slate-400">
      Run all configured agents and refresh their execution activity.
    </p>
  </div>

  <button
    type="button"
    disabled={workflowRunning}
    onClick={async () => {
      setWorkflowRunning(true)
      setWorkflowMessage("")
      setAgentError("")

      try {
        const runResponse = await axios.post(
          `${API}/agents/run`,
          {}
        )

        const activityResponse =
          await axios.get<AgentActivityResponse>(
            `${API}/agents/activity`
          )

        setAgentActivity(activityResponse.data)

        const completed =
          runResponse.data.completed_agents ?? []

        setWorkflowMessage(
          `Workflow completed successfully. ${completed.length} agents executed: ${completed.join(", ")}`
        )
      } catch (error: any) {
        setAgentError(
          error?.response?.data?.detail ??
          error?.message ??
          "Workflow execution failed."
        )
      } finally {
        setWorkflowRunning(false)
      }
    }}
    className="rounded-lg bg-violet-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
  >
    {workflowRunning ? "Running Agents..." : "Run Workflow"}
  </button>
</div>

{workflowMessage && (
  <p className="rounded-lg border border-emerald-400/20 bg-emerald-400/10 p-3 text-sm text-emerald-300">
    {workflowMessage}
  </p>
)}
          <form onSubmit={searchCustomer} className="flex flex-col gap-3 sm:flex-row">
            <input
              value={customerId}
              onChange={event => setCustomerId(event.target.value)}
              inputMode="numeric"
              placeholder="Enter Customer ID, e.g. 106636"
              aria-label="Customer ID"
              className="min-w-0 flex-1 rounded-lg border border-white/10 bg-[#0b1120] px-4 py-3 text-sm text-white"
            />
            <button
              type="submit"
              disabled={customerLoading}
              className="rounded-lg bg-violet-600 px-5 py-3 text-sm font-semibold text-white disabled:opacity-50"
            >
              {customerLoading ? "Searching..." : "Search Customer"}
            </button>
          </form>

          {customerError && (
            <p role="alert" className="rounded-lg border border-rose-400/20 p-4 text-sm text-rose-300">
              {customerError}
            </p>
          )}

          {customerLoading && (
            <p className="text-sm text-slate-300">Loading customer data...</p>
          )}

          {customerData && (
            <>
              <div className="rounded-xl border border-violet-400/20 bg-violet-500/5 p-5">
                <p className="text-xs text-slate-400">Customer ID</p>
                <h3 className="mt-1 text-2xl font-bold text-white">
                  #{customerData.customer.customer_id}
                </h3>
                <p className="mt-2 text-sm text-slate-300">
                  {displayValue(customerData.customer.country_code)} ? {displayValue(customerData.customer.region)}
                </p>
                <span className="mt-3 inline-block rounded-full bg-amber-400/10 px-3 py-1 text-sm text-amber-200">
                  {displayValue(customerData.customer.customer_tier)} Tier
                </span>
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  ["Total Orders", customerData.purchase_summary.total_orders.toLocaleString("en-IN")],
                  ["Total Spending", currency(customerData.purchase_summary.total_spent)],
                  ["Average Order Value", currency(customerData.purchase_summary.average_order_value)],
                  ["Total Items", customerData.purchase_summary.total_items.toLocaleString("en-IN")],
                ].map(([label, value]) => (
                  <div key={label} className={cardClass}>
                    <p className={labelClass}>{label}</p>
                    <p className="mt-3 break-words text-2xl font-bold text-violet-300">{value}</p>
                  </div>
                ))}
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Customer Profile</h3>
                <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">
                  {[
                    ["Age", customerData.customer.age],
                    ["Country", customerData.customer.country_code],
                    ["Region", customerData.customer.region],
                    ["Signup Date", dateFormat(customerData.customer.signup_date)],
                    ["Loyalty Score", customerData.customer.loyalty_score],
                    ["Email Open Rate", customerData.customer.email_open_rate],
                    ["Discount Usage Rate", customerData.customer.discount_usage_rate],
                    ["Average Review Score", customerData.customer.avg_review_score],
                    ["Referral Code", customerData.customer.referral_code],
                    ["Credit Limit", customerData.customer.credit_limit == null ? null : currency(Number(customerData.customer.credit_limit))],
                  ].map(([label, value]) => (
                    <div key={String(label)} className="rounded-lg bg-white/[0.035] p-4">
                      <p className={labelClass}>{label}</p>
                      <p className="mt-2 break-words text-sm font-semibold text-white">{displayValue(value)}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className={cardClass}>
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h3 className="font-semibold text-white">Recent Transactions</h3>
                  <span className="text-xs text-slate-400">
                    Latest purchase: {dateFormat(customerData.purchase_summary.latest_purchase)}
                  </span>
                </div>
                {customerData.recent_transactions.length === 0 ? (
                  <p className="mt-4 text-sm text-slate-400">No transactions found.</p>
                ) : (
                  <div className="mt-4 overflow-x-auto">
                    <table className="w-full min-w-[680px] text-left text-sm">
                      <thead className="text-xs text-slate-400">
                        <tr>
                          <th className="p-3">Transaction ID</th>
                          <th className="p-3">Date</th>
                          <th className="p-3">Order Value</th>
                          <th className="p-3">Items</th>
                          <th className="p-3">Payment</th>
                          <th className="p-3">Shipping</th>
                        </tr>
                      </thead>
                      <tbody>
                        {customerData.recent_transactions.map((row, index) => (
                          <tr key={`${row.transaction_id ?? "txn"}-${index}`} className="border-t border-white/[0.06]">
                            <td className="p-3 text-slate-200">{displayValue(row.transaction_id)}</td>
                            <td className="p-3 text-slate-300">{dateFormat(row.transaction_timestamp)}</td>
                            <td className="p-3 text-emerald-300">
                              {row.order_value == null ? "N/A" : currency(row.order_value)}
                            </td>
                            <td className="p-3 text-slate-300">{displayValue(row.items_count)}</td>
                            <td className="p-3 text-slate-300">{displayValue(row.payment_method)}</td>
                            <td className="p-3 text-slate-300">{displayValue(row.shipping_speed)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
              <p className="text-xs text-slate-500">Missing dataset values are displayed as N/A.</p>
            </>
          )}
        </div>
      )}

      {activePage === 'Sales Analytics' && sales && (
        <div className="mt-6 space-y-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className={cardClass}>
              <p className={labelClass}>Total Customers</p>
              <p className="mt-3 text-2xl font-bold text-white">
                {sales.kpis.total_customers.toLocaleString('en-IN')}
              </p>
            </div>
            <div className={cardClass}>
              <p className={labelClass}>Transactions</p>
              <p className="mt-3 text-2xl font-bold text-white">
                {sales.kpis.total_transactions.toLocaleString('en-IN')}
              </p>
            </div>
            <div className={cardClass}>
              <p className={labelClass}>Historical Revenue</p>
              <p className="mt-3 text-2xl font-bold text-emerald-300">
                {currency(sales.kpis.total_revenue)}
              </p>
            </div>
            <div className={cardClass}>
              <p className={labelClass}>Historical Purchase Rate</p>
              <p className="mt-3 text-2xl font-bold text-violet-300">
                {sales.kpis.historical_purchase_rate}%
              </p>
            </div>
          </div>

          <div className={cardClass}>
            <h3 className="font-semibold text-white">Monthly Revenue</h3>
            <p className="mt-1 text-xs text-slate-400">
              Historical data from the backend; not live 2026 revenue.
            </p>
            <div className="mt-5 space-y-4">
              {sales.monthly_revenue.map(row => {
                const maxRevenue = Math.max(
                  ...sales.monthly_revenue.map(item => item.revenue),
                  1,
                )
                const width = Math.max(2, (row.revenue / maxRevenue) * 100)
                return (
                  <div key={row.month}>
                    <div className="mb-1 flex items-center justify-between gap-3 text-sm">
                      <span className="text-slate-300">{row.month}</span>
                      <span className="text-emerald-300">{currency(row.revenue)}</span>
                    </div>
                    <div className="h-2.5 overflow-hidden rounded-full bg-white/10">
                      <div
                        className="h-full rounded-full bg-emerald-500"
                        style={{ width: `${width}%` }}
                      />
                    </div>
                  </div>
                )
              })}
            </div>
          </div>

          <div className={cardClass}>
            <h3 className="font-semibold text-white">Customer Tier Distribution</h3>
            <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
              {sales.customer_tiers.map(tier => (
                <div key={tier.name} className="rounded-lg bg-white/[0.04] p-4">
                  <p className={labelClass}>{tier.name}</p>
                  <p className="mt-2 text-xl font-semibold text-white">
                    {tier.customers.toLocaleString('en-IN')}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    {((tier.customers / sales.kpis.total_customers) * 100).toFixed(1)}% of customers
                  </p>
                </div>
              ))}
            </div>
          </div>
          <p className="text-xs text-slate-500">
            Data generated: {new Date(sales.generated_at).toLocaleString()}
          </p>
        </div>
      )}

{activePage === 'Customer Lifetime Value' && (
  <div className="mt-6 space-y-5">

    {clvLoading && (
      <p className="text-sm text-violet-300">
        Loading Customer Lifetime Value...
      </p>
    )}

    {clvError && (
      <p className="rounded-lg border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
        {clvError}
      </p>
    )}

    {clvData && (
      <>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {[
            ['Total Customers', clvData.summary.total_customers.toLocaleString('en-IN')],
            ['Active Customers', clvData.summary.active_customers.toLocaleString('en-IN')],
            ['Total Revenue', `$${clvData.summary.total_revenue.toLocaleString('en-US', { maximumFractionDigits: 2 })}`],
            ['Average Historical CLV', `$${clvData.summary.average_clv_purchasing_customers.toFixed(2)}`],
          ].map(([label, value]) => (
            <div key={label} className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
              <p className="text-sm text-slate-400">{label}</p>
              <p className="mt-2 text-2xl font-bold text-white">{value}</p>
            </div>
          ))}
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
            <p className="text-sm text-slate-400">Repeat Customers</p>
            <p className="mt-2 text-xl font-bold text-emerald-400">
              {clvData.summary.repeat_customers.toLocaleString('en-IN')}
            </p>
          </div>

          <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
            <p className="text-sm text-slate-400">One-time Customers</p>
            <p className="mt-2 text-xl font-bold text-amber-400">
              {clvData.summary.one_time_customers.toLocaleString('en-IN')}
            </p>
          </div>

          <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
            <p className="text-sm text-slate-400">Average Order Value</p>
            <p className="mt-2 text-xl font-bold text-white">
              ${clvData.summary.average_order_value.toFixed(2)}
            </p>
          </div>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
          <h3 className="text-lg font-semibold text-white">
            Customer Lifetime Value Analysis
          </h3>
          <p className="mt-1 text-sm text-slate-400">
            Search customers by Customer ID.
          </p>

          <form
            className="mt-4 flex flex-col gap-3 sm:flex-row"
            onSubmit={event => {
              event.preventDefault()
              setClvQuery(clvSearch.trim())
            }}
          >
            <input
              value={clvSearch}
              onChange={event => setClvSearch(event.target.value)}
              placeholder="Enter Customer ID"
              className="min-w-0 flex-1 rounded-lg border border-white/10 bg-slate-900 px-4 py-3 text-white outline-none focus:border-violet-500"
            />
            <button
              type="submit"
              className="rounded-lg bg-violet-600 px-5 py-3 text-sm font-medium text-white hover:bg-violet-500"
            >
              Search Customer
            </button>
            <button
              type="button"
              onClick={() => {
                setClvSearch('')
                setClvQuery('')
              }}
              className="rounded-lg border border-white/10 px-5 py-3 text-sm text-slate-300 hover:bg-white/5"
            >
              Reset
            </button>
          </form>

          <div className="mt-5 overflow-x-auto">
            <table className="w-full min-w-[850px] text-left text-sm">
              <thead className="text-slate-400">
                <tr>
                  <th className="p-3">Customer ID</th>
                  <th className="p-3">Tier</th>
                  <th className="p-3">Orders</th>
                  <th className="p-3">Total Spent</th>
                  <th className="p-3">Average Order</th>
                  <th className="p-3">First Purchase</th>
                  <th className="p-3">Last Purchase</th>
                </tr>
              </thead>
              <tbody>
                {clvData.customers.map(customer => (
                  <tr
                    key={customer.customer_id}
                    className="border-t border-white/[0.06]"
                  >
                    <td className="p-3 text-white">{customer.customer_id}</td>
                    <td className="p-3 text-violet-300">
                      {customer.customer_tier ?? '—'}
                    </td>
                    <td className="p-3 text-slate-300">{customer.total_orders}</td>
                    <td className="p-3 text-emerald-300">
                      ${customer.total_spent.toFixed(2)}
                    </td>
                    <td className="p-3 text-slate-300">
                      ${customer.average_order_value.toFixed(2)}
                    </td>
                    <td className="p-3 text-slate-400">
                      {customer.first_purchase ?? '—'}
                    </td>
                    <td className="p-3 text-slate-400">
                      {customer.last_purchase ?? '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {clvData.customers.length === 0 && (
              <p className="p-5 text-center text-sm text-slate-400">
                No matching customers found.
              </p>
            )}
          </div>

          <p className="mt-3 text-xs text-slate-500">
            Showing {clvData.customers.length} of {clvData.total_filtered.toLocaleString('en-IN')} matching customers.
          </p>
        </div>

        <p className="text-xs text-amber-300">
          Note: CLV shown here is historical customer spend, not a prediction
          of future lifetime value.
        </p>
      </>
    )}
  </div>
)}


      {activePage === 'Revenue Forecasting' && (
        <div className="mt-6">
          {!loading && data.length === 0 && !error && (
            <p className="text-sm text-slate-400">No forecast rows returned by the API.</p>
          )}
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-slate-400">
                <tr>
                  <th className="p-3">Month</th>
                  <th className="p-3">Forecast Revenue</th>
                </tr>
              </thead>
              <tbody>
                {data.map((row, index) => (
                  <tr key={`${row.month}-${index}`} className="border-t border-white/[0.06]">
                    <td className="p-3 text-slate-200">{row.month ?? '—'}</td>
                    <td className="p-3 text-emerald-300">
                      {currency(Number(row.forecast_revenue ?? row.predicted_revenue ?? row.revenue ?? 0))}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activePage === 'Churn Intelligence' && (
        <div className="mt-6 space-y-5">
          <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
            <h3 className="text-lg font-semibold text-white">Customer Churn Prediction</h3>
            <p className="mt-1 text-sm text-slate-400">
              Enter a customer ID. GrowthMind AI will automatically build the required 67 features from CSV data.
            </p>

            <label className="mb-2 mt-5 block text-sm text-slate-300">
              Customer ID
            </label>
            <input
              type="number"
              min="0"
              value={customerId}
              onChange={event => setCustomerId(event.target.value)}
              onKeyDown={event => {
                if (event.key === 'Enter' && !churnLoading) predictChurn()
              }}
              placeholder="Enter customer ID"
              className="w-full rounded-lg border border-white/10 bg-slate-900 px-4 py-3 text-white outline-none focus:border-violet-500"
            />

            <button
              onClick={predictChurn}
              disabled={churnLoading}
              className="mt-4 rounded-lg bg-violet-600 px-5 py-3 text-sm font-medium text-white hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {churnLoading ? 'Analyzing Customer...' : 'Analyze Customer'}
            </button>

            {churnError && (
              <p className="mt-4 rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-300">
                {churnError}
              </p>
            )}
          </div>

          {churnResult !== null && (
            <div className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
                  <p className="text-sm text-slate-400">Churn Probability</p>
                  <p className="mt-2 text-3xl font-bold text-white">
                    {(((churnResult as any).result.churn_probability) * 100).toFixed(2)}%
                  </p>
                </div>

                <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
                  <p className="text-sm text-slate-400">Risk Classification</p>
                  <p className={`mt-2 text-2xl font-bold ${
                    (churnResult as any).result.churn_risk === 1
                      ? 'text-red-400'
                      : 'text-emerald-400'
                  }`}>
                    {(churnResult as any).result.churn_risk === 1 ? 'High Risk' : 'Lower Risk'}
                  </p>
                </div>
              </div>

              <div className="rounded-xl border border-white/10 bg-[#0b1120] p-5">
                <h4 className="font-semibold text-white">Prediction Details</h4>
                <div className="mt-3 grid gap-3 text-sm sm:grid-cols-2">
                  <p className="text-slate-400">Customer ID: <span className="text-white">{(churnResult as any).customer_id}</span></p>
                  <p className="text-slate-400">Model: <span className="text-white">{(churnResult as any).result.model}</span></p>
                  <p className="text-slate-400">Raw Features: <span className="text-white">{(churnResult as any).result.raw_features}</span></p>
                  <p className="text-slate-400">Processed Features: <span className="text-white">{(churnResult as any).result.processed_features}</span></p>
                  <p className="text-slate-400">Threshold: <span className="text-white">{(churnResult as any).result.threshold}</span></p>
                  <p className="text-slate-400">Snapshot: <span className="text-white">{(churnResult as any).result.snapshot_date}</span></p>
                </div>
                <p className="mt-4 text-xs text-amber-300">
                  {(churnResult as any).result.target_caveat}
                </p>
              </div>
            </div>
          )}
        </div>
      )}
      {activePage === 'AI Growth Chat' && (
  <div className="mt-6 space-y-5">

    <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
      <div className="flex items-center gap-2">
        <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
        <p className="text-sm font-medium text-emerald-300">
          AI Assistant Connected
        </p>
      </div>
      <p className="mt-1 text-xs text-slate-400">
        Powered by Ollama � qwen3:4b
      </p>
    </div>

    <div className="min-h-[350px] max-h-[500px] space-y-4 overflow-y-auto rounded-xl border border-white/10 bg-[#0b1120] p-4">

      {chatMessages.length === 0 && (
        <div className="py-16 text-center">
          <h3 className="text-xl font-semibold text-white">
            Welcome to GrowthMind AI
          </h3>
          <p className="mt-2 text-sm text-slate-400">
            Ask me about customer behavior, sales, churn,
            revenue forecasting and business growth.
          </p>
        </div>
      )}

      {chatMessages.map((item, index) => (
        <div
          key={index}
          className={`flex ${
            item.role === 'user' ? 'justify-end' : 'justify-start'
          }`}
        >
          <div
            className={`max-w-[85%] whitespace-pre-wrap rounded-xl p-4 text-sm leading-6 ${
              item.role === 'user'
                ? 'bg-violet-600 text-white'
                : 'border border-white/10 bg-[#182235] text-slate-200'
            }`}
          >
            <p className="mb-1 text-xs font-semibold opacity-70">
              {item.role === 'user' ? 'You' : 'GrowthMind AI'}
            </p>
            {item.content}
          </div>
        </div>
      ))}

      {chatLoading && (
        <p className="text-sm text-emerald-300">
          GrowthMind AI is thinking...
        </p>
      )}

      {chatError && (
        <p className="text-sm text-rose-300">
          {chatError}
        </p>
      )}
    </div>

    <form onSubmit={sendChatMessage} className="flex gap-3">
       <input
        value={chatInput}
        onChange={event => setChatInput(event.target.value)}
        placeholder="Ask GrowthMind AI anything..."
        disabled={chatLoading}
        className="min-w-0 flex-1 rounded-lg border border-white/10 bg-[#0b1120] px-4 py-3 text-sm text-white outline-none focus:border-violet-500"
      />

      <button
        type="submit"
        disabled={chatLoading || !chatInput.trim()}
        className="rounded-lg bg-violet-600 px-6 py-3 text-sm font-semibold text-white hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {chatLoading ? 'Sending...' : 'Send'}
      </button>
    </form>

    <button
      type="button"
      onClick={() => {
        setChatMessages([])
        setChatError('')
      }}
      className="text-xs text-slate-400 hover:text-white"
    >
      Clear conversation
    </button>

  </div>
)}
{activePage === 'Customer Segmentation' && (
  <div className="mt-6 space-y-6">

    {/* Historical data notice */}
    <div className="flex flex-col justify-between gap-3 rounded-xl border border-amber-400/20 bg-amber-400/5 p-4 sm:flex-row sm:items-center">
      <div>
        <p className="font-semibold text-amber-200">
          Historical Customer Segmentation
        </p>
        <p className="mt-1 text-xs leading-5 text-slate-400">
          Segmentation reference date: {segmentation
            ? dateFormat(segmentation.reference_date)
            : '27 Sep 2024'}.
          These are historical dataset insights, not live customer activity.
        </p>
      </div>

      <button
        type="button"
        onClick={() => setSegmentRefresh(value => value + 1)}
        disabled={segmentLoading}
        className="rounded-lg border border-violet-400/20 bg-violet-500/10 px-4 py-2 text-xs font-semibold text-violet-200 disabled:opacity-50"
      >
        {segmentLoading ? 'Refreshing...' : 'Refresh Segments'}
      </button>
    </div>

    {segmentError && (
      <div role="alert" className="rounded-xl border border-rose-400/20 bg-rose-500/5 p-4 text-sm text-rose-300">
        {segmentError}
        <button
          type="button"
          onClick={() => setSegmentRefresh(value => value + 1)}
          className="ml-3 underline"
        >
          Try again
        </button>
      </div>
    )}

    {segmentLoading && !segmentation && (
      <div className={cardClass}>
        <p className="text-sm text-slate-300">
          Analysing 200,000 customer records...
        </p>
      </div>
    )}

    {segmentation && (
      <>
        {/* KPI cards */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <div className={cardClass}>
            <p className={labelClass}>Total Customers</p>
            <p className="mt-3 text-2xl font-bold text-white">
              {segmentation.total_customers.toLocaleString('en-IN')}
            </p>
          </div>

          <div className={cardClass}>
            <p className={labelClass}>Customer Segments</p>
            <p className="mt-3 text-2xl font-bold text-violet-300">
              {segmentation.total_segments}
            </p>
          </div>

          <div className={cardClass}>
            <p className={labelClass}>Customers at Risk</p>
            <p className="mt-3 text-2xl font-bold text-rose-300">
              {(segmentation.segments.find(s => s.segment === 'At Risk')
                ?.customer_count ?? 0).toLocaleString('en-IN')}
            </p>
          </div>

          <div className={cardClass}>
            <p className={labelClass}>Never Purchased</p>
            <p className="mt-3 text-2xl font-bold text-amber-300">
              {(segmentation.segments.find(s => s.segment === 'Never Purchased')
                ?.customer_count ?? 0).toLocaleString('en-IN')}
            </p>
          </div>
        </div>

        {/* Segment distribution */}
        <div className={cardClass}>
          <h3 className="font-semibold text-white">
            Customer Segment Distribution
          </h3>
          <p className="mt-1 text-xs text-slate-400">
            Percentage of the complete customer base
          </p>

          <div className="mt-6 space-y-5">
            {segmentation.segments.map((segment, index) => {
              const barColors = [
                'bg-violet-500',
                'bg-cyan-500',
                'bg-rose-500',
                'bg-emerald-500',
                'bg-amber-500',
                'bg-blue-500',
                'bg-pink-500',
              ]

              return (
                <div key={segment.segment}>
                  <div className="mb-2 flex flex-wrap justify-between gap-2 text-sm">
                    <span className="font-medium text-slate-200">
                      {segment.segment}
                    </span>
                    <span className="text-slate-400">
                      {segment.customer_count.toLocaleString('en-IN')}
                      {' '}customers � {segment.customer_percentage}%
                    </span>
                  </div>

                  <div className="h-3 overflow-hidden rounded-full bg-white/10">
                    <div
                      className={`h-full rounded-full ${barColors[index % barColors.length]}`}
                      style={{
                        width: `${segment.customer_percentage}%`,
                      }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* Business insights */}
        <div className={cardClass}>
          <h3 className="font-semibold text-white">
            AI Business Recommendations
          </h3>
          <p className="mt-1 text-xs text-slate-400">
            Rule-based recommendations derived from actual segment metrics.
          </p>

          <div className="mt-5 grid grid-cols-1 gap-4 lg:grid-cols-2">

            {segmentation.segments.map(segment => {
              const recommendations: Record<string, string> = {
                'Potential Loyalists':
                  'Encourage repeat purchases using loyalty rewards, personalised product recommendations and relevant cross-sell offers.',
                'Hibernating':
                  'Run a customer reactivation campaign with personalised reminders and carefully targeted incentives.',
                'At Risk':
                  'Prioritise retention with win-back communication, customer support follow-ups and relevant exclusive offers.',
                'Loyal Customers':
                  'Reward loyalty through VIP benefits, early access and referral programmes.',
                'Never Purchased':
                  'Improve first-purchase conversion through onboarding emails, product education and introductory offers.',
                'Regular Customers':
                  'Encourage higher purchase frequency with relevant bundles and personalised recommendations.',
                'New Customers':
                  'Build engagement after the first order with onboarding journeys and a second-purchase incentive.',
              }

              const isHighPriority =
                segment.segment === 'At Risk' ||
                segment.segment === 'Hibernating'

              return (
                <div
                  key={segment.segment}
                  className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-4"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h4 className="font-semibold text-white">
                      {segment.segment}
                    </h4>
                    <span className={`rounded-full px-2.5 py-1 text-[10px] ${
                      isHighPriority
                        ? 'bg-rose-400/10 text-rose-300'
                        : 'bg-violet-400/10 text-violet-300'
                    }`}>
                      {isHighPriority ? 'High Priority' : 'Growth Opportunity'}
                    </span>
                  </div>

                  <p className="mt-3 text-xs leading-6 text-slate-400">
                    {recommendations[segment.segment] ??
                      'Review customer behaviour and create a targeted engagement strategy.'}
                  </p>

                  <p className="mt-3 text-xs font-medium text-slate-300">
                    {segment.customer_count.toLocaleString('en-IN')} customers
                    {' '}� {segment.customer_percentage}%
                  </p>
                </div>
              )
            })}
          </div>
        </div>

        {/* Detailed metrics table */}
        <div className={cardClass}>
          <h3 className="font-semibold text-white">
            Detailed Segment Performance
          </h3>
          <p className="mt-1 text-xs text-slate-400">
            Revenue and customer behaviour metrics by segment
          </p>

          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[850px] text-left text-sm">
              <thead className="text-xs text-slate-400">
                <tr>
                  <th className="p-3">Segment</th>
                  <th className="p-3">Customers</th>
                  <th className="p-3">Share</th>
                  <th className="p-3">Total Revenue</th>
                  <th className="p-3">Avg Revenue</th>
                  <th className="p-3">Avg Orders</th>
                  <th className="p-3">Avg Recency</th>
                  <th className="p-3">Review Score</th>
                </tr>
              </thead>

              <tbody>
                {segmentation.segments.map(segment => (
                  <tr
                    key={segment.segment}
                    className="border-t border-white/[0.06]"
                  >
                    <td className="p-3 font-medium text-white">
                      {segment.segment}
                    </td>
                    <td className="p-3 text-slate-300">
                      {segment.customer_count.toLocaleString('en-IN')}
                    </td>
                    <td className="p-3 text-slate-300">
                      {segment.customer_percentage}%
                    </td>
                    <td className="p-3 text-emerald-300">
                      {currency(segment.total_revenue)}
                    </td>
                    <td className="p-3 text-slate-300">
                      {currency(segment.average_revenue)}
                    </td>
                    <td className="p-3 text-slate-300">
                      {segment.average_frequency.toFixed(2)}
                    </td>
                    <td className="p-3 text-slate-300">
                      {segment.average_recency_days == null
                        ? 'N/A'
                        : `${segment.average_recency_days.toFixed(0)} days`}
                    </td>
                    <td className="p-3 text-slate-300">
                      {segment.average_review_score.toFixed(2)} / 5
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <p className="text-xs text-slate-500">
          Source: customers.csv and transactions.csv. Segments are generated
          using historical RFM-based customer behaviour. Average recency is
          unavailable for customers who have never purchased.
        </p>
      </>
    )}
  </div>
)}

      { activePage !== 'Sales Analytics' &&
        activePage !== 'AI Business Recommendations' &&
        activePage !== 'What-If Business Simulator' &&
        activePage !== 'Customer Segmentation' &&
        activePage !== 'Revenue Forecasting' &&
        activePage !== 'Churn Intelligence' &&
        activePage !== 'Marketing Intelligence' &&
        activePage !== 'Agent Activity' &&
        activePage !== 'Customer 360' &&
        activePage !== 'AI Growth Chat' &&
       activePage !== 'AI Business Report Generator' &&
       activePage !== 'Customer Experience Analysis' &&
       activePage !== 'What-If Business Simulator' && (
          <div className="mt-6 rounded-lg border border-amber-400/20 bg-amber-400/5 p-4">
            <p className="text-sm text-amber-200">This page needs its dedicated data/API integration.</p>
            <p className="mt-2 text-xs text-slate-400">
              We will connect this module to its real data source next.
            </p>
          </div>
        )}

              {activePage === "Marketing Intelligence" && (
        <div className="mt-6 space-y-6">
          {marketingError && (
            <p role="alert" className="text-sm text-rose-300">
              {marketingError}
            </p>
          )}

          {marketing && (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {[
                  ["Total Campaigns", marketing.kpis?.total_campaigns],
                  ["Total Budget", marketing.kpis?.total_budget == null
                    ? "N/A" : currency(marketing.kpis.total_budget)],
                  ["Average Budget", marketing.kpis?.average_budget == null
                    ? "N/A" : currency(marketing.kpis.average_budget)],
                  ["Campaign Types", marketing.kpis?.campaign_types],
                  ["Target Regions", marketing.kpis?.target_regions],
                  ["Missing Budget Records", marketing.kpis?.budget_records_missing],
                ].map(([label, value]) => (
                  <div key={String(label)} className={cardClass}>
                    <p className={labelClass}>{label}</p>
                    <p className="mt-3 text-2xl font-bold text-violet-300">
                      {value == null ? "N/A" : String(value)}
                    </p>
                  </div>
                ))}
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Campaign Budget by Type</h3>
                <div className="mt-4 space-y-4">
                  {(marketing.campaign_type_summary ??
                    marketing.campaign_types_summary ??
                    marketing.by_type ?? []).map((row, index) => {
                    const name = String(
                      row.campaign_type ?? row.type ?? row.name ?? `Type ${index + 1}`
                    )
                    const budget = Number(
                      row.total_budget ?? row.budget ?? row.budget_sum ?? 0
                    )
                    const rows = marketing.campaign_type_summary ??
                      marketing.campaign_types_summary ?? marketing.by_type ?? []
                    const maxBudget = Math.max(
                      ...rows.map(item => Number(
                        item.total_budget ?? item.budget ?? item.budget_sum ?? 0
                      )), 1
                    )

                    return (
                      <div key={`${name}-${index}`}>
                        <div className="mb-2 flex justify-between gap-3 text-sm">
                          <span className="text-slate-300">{name}</span>
                          <span className="text-emerald-300">{currency(budget)}</span>
                        </div>
                        <div className="h-2.5 overflow-hidden rounded-full bg-white/10">
                          <div
                            className="h-full rounded-full bg-violet-500"
                            style={{
                              width: `${Math.max(0, Math.min(100, budget / maxBudget * 100))}%`,
                            }}
                          />
                        </div>
                        <p className="mt-1 text-xs text-slate-500">
                          {row.campaigns ?? row.total_campaigns ?? row.count ?? 0} campaigns
                        </p>
                      </div>
                    )
                  })}

                  {(marketing.campaign_type_summary ??
                    marketing.campaign_types_summary ??
                    marketing.by_type ?? []).length === 0 && (
                    <p className="text-sm text-slate-400">
                      Campaign breakdown API response mein available nahi hai.
                    </p>
                  )}
                </div>
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Top Target Regions</h3>
                <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">
                  {(marketing.region_summary ?? []).map((row, index) => (
                    <div key={index} className="rounded-lg bg-white/[0.04] p-4">
                      <p className={labelClass}>
                        {String(row.region ?? row.target_region ?? row.name ?? "Region")}
                      </p>
                      <p className="mt-2 text-lg font-semibold text-white">
                        {String(row.campaigns ?? row.count ?? row.total_campaigns ?? 0)} campaigns
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Campaign Records</h3>
                <p className="mt-1 text-xs text-slate-400">
                  Showing up to 50 records returned by the API.
                </p>
                <div className="mt-4 overflow-x-auto">
                  <table className="w-full min-w-[600px] text-left text-sm">
                    <thead className="text-xs text-slate-400">
                      <tr>
                        <th className="p-3">Campaign ID</th>
                        <th className="p-3">Type</th>
                        <th className="p-3">Region</th>
                        <th className="p-3">Budget</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(marketing.campaigns ?? []).slice(0, 50).map((row, index) => (
                        <tr key={String(row.campaign_id ?? row.id ?? index)}
                            className="border-t border-white/[0.06]">
                          <td className="p-3 text-slate-200">
                            {displayValue(row.campaign_id ?? row.id)}
                          </td>
                          <td className="p-3 text-slate-300">
                            {displayValue(row.campaign_type ?? row.type)}
                          </td>
                          <td className="p-3 text-slate-300">
                            {displayValue(row.target_region ?? row.region)}
                          </td>
                          <td className="p-3 text-emerald-300">
                            {row.budget == null ? "N/A" : currency(Number(row.budget))}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {(marketing.data_limitations ?? marketing.limitations ?? []).length > 0 && (
                <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
                  <h3 className="font-semibold text-amber-200">Data Limitations</h3>
                  <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-300">
                    {(marketing.data_limitations ?? marketing.limitations ?? []).map(
                      (item, index) => <li key={index}>{item}</li>
                    )}
                  </ul>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {activePage === "Agent Activity" && (
        <div className="mt-6 space-y-6">
          {agentError && (
            <p role="alert" className="text-sm text-rose-300">{agentError}</p>
          )}

          {agentActivity && (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className={cardClass}>
                  <p className={labelClass}>Workflow Configuration</p>
                  <p className="mt-3 text-xl font-semibold text-white">
                    {agentActivity.workflow_configured ? "Configured" : "Not Connected"}
                  </p>
                </div>
                <div className={cardClass}>
                  <p className={labelClass}>Execution Tracking</p>
                  <p className="mt-3 text-xl font-semibold text-white">
                    {agentActivity.execution_tracking_enabled ? "Enabled" : "Not Enabled"}
                  </p>
                </div>
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Workflow Status</h3>
                <p className="mt-3 text-sm leading-6 text-slate-300">
                  {agentActivity.message ?? "Status message not provided."}
                </p>
                <p className="mt-3 text-xs text-slate-500">
                  Last checked: {agentActivity.generated_at
                    ? new Date(agentActivity.generated_at).toLocaleString("en-IN")
                    : "Unavailable"}
                </p>
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Registered Agents</h3>
                {(agentActivity.agents ?? []).length === 0 ? (
                  <p className="mt-3 text-sm text-slate-400">
                    API ne abhi registered agent records return nahi kiye hain.
                  </p>
                ) : (
                  <div className="mt-4 space-y-3">
                    {agentActivity.agents?.map((agent, index) => (
                      <div key={index} className="rounded-lg bg-white/[0.04] p-4">
                        <p className="font-medium text-white">
                          {String(agent.name ?? agent.agent_name ?? `Agent ${index + 1}`)}
                        </p>
                        <p className="mt-1 text-sm text-slate-400">
                          {String(agent.status ?? "Status unavailable")}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className={cardClass}>
                <h3 className="font-semibold text-white">Execution Events</h3>
                {(agentActivity.events ?? []).length === 0 ? (
                  <p className="mt-3 text-sm text-slate-400">
                    Abhi koi execution event record nahi hua.
                  </p>
                ) : (
                  <div className="mt-4 space-y-3">
                    {agentActivity.events?.map((event, index) => (
                      <div key={index} className="rounded-lg border border-white/[0.06] p-4">
                        <p className="font-medium text-white">
                          {String(event.agent ?? event.agent_name ?? event.name ?? `Event ${index + 1}`)}
                        </p>
                        <p className="mt-1 text-sm text-slate-300">
                          {String(event.message ?? event.action ?? event.status ?? "Details unavailable")}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}

      {activePage === 'AI Business Recommendations' && (
  <div className="mt-6 space-y-6">

    {/* Header and refresh */}
    <div className="flex flex-col justify-between gap-3 rounded-xl border border-violet-400/20 bg-violet-500/5 p-4 sm:flex-row sm:items-center">
      <div>
        <h3 className="font-semibold text-white">
          AI-Powered Business Recommendations
        </h3>
        <p className="mt-1 text-xs text-slate-400">
          Actionable insights generated from historical customer and campaign data.
        </p>
      </div>

      <button
        type="button"
        onClick={() => setRecommendationRefresh(value => value + 1)}
        disabled={recommendationLoading}
        className="rounded-lg border border-violet-400/20 bg-violet-500/10 px-4 py-2 text-xs font-semibold text-violet-200 disabled:opacity-50"
      >
        {recommendationLoading ? 'Refreshing...' : 'Refresh Recommendations'}
      </button>
    </div>

    {/* Error */}
    {recommendationError && (
      <div
        role="alert"
        className="rounded-xl border border-rose-400/20 bg-rose-500/5 p-4 text-sm text-rose-300"
      >
        {recommendationError}
        <button
          type="button"
          onClick={() => setRecommendationRefresh(value => value + 1)}
          className="ml-3 underline"
        >
          Try again
        </button>
      </div>
    )}

    {/* Loading */}
    {recommendationLoading && !recommendations && (
      <div className={cardClass}>
        <p className="text-sm text-slate-300">
          Analysing historical customer and campaign data...
        </p>
      </div>
    )}

    {/* Recommendation data */}
    {recommendations && (
      <>
        {/* KPI cards */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

          <div className={cardClass}>
            <p className={labelClass}>Customers Analysed</p>
            <p className="mt-3 text-2xl font-bold text-white">
              {recommendations.total_customers_analyzed.toLocaleString('en-IN')}
            </p>
          </div>

          <div className={cardClass}>
            <p className={labelClass}>Total Recommendations</p>
            <p className="mt-3 text-2xl font-bold text-violet-300">
              {recommendations.total_recommendations}
            </p>
          </div>

          <div className={cardClass}>
            <p className={labelClass}>High Priority</p>
            <p className="mt-3 text-2xl font-bold text-rose-300">
              {recommendations.recommendations.filter(
                item => item.priority === 'High'
              ).length}
            </p>
          </div>

          <div className={cardClass}>
            <p className={labelClass}>Estimated Opportunity</p>
            <p className="mt-3 text-2xl font-bold text-emerald-300">
              {currency(
                recommendations.recommendations.reduce(
                  (total, item) =>
                    total + (item.estimated_opportunity ?? 0),
                  0
                )
              )}
            </p>
            <p className="mt-1 text-[10px] text-slate-500">
              Illustrative scenario only
            </p>
          </div>
        </div>

        {/* Historical data notice */}
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <p className="text-sm font-semibold text-amber-200">
            Historical Data Notice
          </p>
          <p className="mt-1 text-xs leading-5 text-slate-400">
            Analysis reference date: {dateFormat(
              recommendations.analysis_reference_date
            )}. These recommendations use historical data and do not represent
            live customer activity.
          </p>
          <p className="mt-2 text-xs leading-5 text-amber-200/80">
            {recommendations.estimated_opportunity_note}
          </p>
        </div>

        {/* Recommendation cards */}
        <div>
          <div className="mb-4">
            <h3 className="font-semibold text-white">
              Recommended Business Actions
            </h3>
            <p className="mt-1 text-xs text-slate-400">
              Prioritised actions based on customer behaviour and campaign data.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
            {recommendations.recommendations.map((item, index) => (
              <div
                key={`${item.title}-${index}`}
                className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-5"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-[11px] font-medium text-violet-300">
                    {item.category}
                  </span>

                  <span
                    className={`rounded-full px-3 py-1 text-[10px] font-semibold ${
                      item.priority === 'High'
                        ? 'bg-rose-400/10 text-rose-300'
                        : item.priority === 'Medium'
                          ? 'bg-amber-400/10 text-amber-200'
                          : 'bg-emerald-400/10 text-emerald-300'
                    }`}
                  >
                    {item.priority} Priority
                  </span>
                </div>

                <h4 className="mt-3 text-base font-semibold text-white">
                  {item.title}
                </h4>

                <p className="mt-2 text-sm leading-6 text-slate-400">
                  {item.insight}
                </p>

                <div className="mt-4 grid grid-cols-2 gap-3">
                  <div className="rounded-lg bg-white/[0.035] p-3">
                    <p className="text-[10px] text-slate-500">
                      Affected Customers
                    </p>
                    <p className="mt-1 text-sm font-semibold text-white">
                      {item.affected_customers.toLocaleString('en-IN')}
                    </p>
                  </div>

                  <div className="rounded-lg bg-white/[0.035] p-3">
                    <p className="text-[10px] text-slate-500">
                      Historical Revenue
                    </p>
                    <p className="mt-1 text-sm font-semibold text-white">
                      {currency(item.historical_revenue)}
                    </p>
                  </div>
                </div>

                {item.estimated_opportunity !== null && (
                  <div className="mt-3 rounded-lg border border-emerald-400/10 bg-emerald-400/5 p-3">
                    <p className="text-[10px] text-emerald-300">
                      Illustrative Estimated Opportunity
                    </p>
                    <p className="mt-1 text-lg font-bold text-emerald-200">
                      {currency(item.estimated_opportunity)}
                    </p>
                  </div>
                )}

                <div className="mt-4">
                  <p className="text-xs font-semibold text-slate-200">
                    Recommended Action
                  </p>
                  <p className="mt-2 text-xs leading-6 text-slate-400">
                    {item.recommended_action}
                  </p>
                </div>

                {item.opportunity_assumption && (
                  <p className="mt-3 border-t border-white/[0.06] pt-3 text-[10px] leading-5 text-slate-500">
                    {item.opportunity_assumption}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      </>
    )}
  </div>
)}

      {activePage === "What-If Business Simulator" && (
        <div className="mt-6 space-y-6">
          <div className="rounded-xl border border-violet-400/20 bg-violet-500/5 p-5">
            <h3 className="text-base font-semibold text-white">Business Growth Scenario</h3>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              Adjust the business assumptions below and estimate their combined impact on revenue.
            </p>

            <div className="mt-5 grid grid-cols-1 gap-5 md:grid-cols-3">
              {([
                { key: 'customer_growth_pct', label: 'Customer Growth', value: simInputs.customer_growth_pct },
                { key: 'retention_improvement_pct', label: 'Retention Improvement', value: simInputs.retention_improvement_pct },
                { key: 'aov_increase_pct', label: 'Average Order Value Increase', value: simInputs.aov_increase_pct },
              ] as const).map(item => (
                <label key={item.key} className="block">
                  <span className="text-sm text-slate-300">{item.label}</span>
                  <div className="mt-2 flex items-center gap-2">
                    <input
                      type="number"
                      min="-100"
                      max="500"
                      step="1"
                      value={item.value}
                      onChange={event => setSimInputs(current => ({
                        ...current,
                        [item.key]: Number(event.target.value),
                      }))}
                      className="w-full rounded-lg border border-white/10 bg-[#0b1120] px-3 py-3 text-white"
                    />
                    <span className="text-slate-400">%</span>
                  </div>
                  <span className="mt-1 block text-xs text-slate-500">Allowed range: -100% to 500%</span>
                </label>
              ))}
            </div>

            <button
              type="button"
              onClick={runSimulation}
              disabled={simLoading || Object.values(simInputs).some(value => !Number.isFinite(value) || value < -100 || value > 500)}
              className="mt-6 rounded-lg bg-violet-600 px-6 py-3 text-sm font-semibold text-white hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {simLoading ? 'Running Simulation...' : 'Run Simulation'}
            </button>
          </div>

          {simError && (
            <p role="alert" className="rounded-lg border border-rose-400/20 bg-rose-400/5 p-4 text-sm text-rose-300">
              {simError}
            </p>
          )}

          {simResult && (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  { label: 'Baseline Revenue', value: currency(simResult.baseline.total_revenue) },
                  { label: 'Projected Revenue', value: currency(simResult.projection.estimated_revenue) },
                  { label: 'Revenue Increase', value: currency(simResult.projection.revenue_increase) },
                  { label: 'Revenue Growth', value: `${simResult.projection.revenue_growth_pct}%` },
                ].map(item => (
                  <div key={item.label} className={cardClass}>
                    <p className={labelClass}>{item.label}</p>
                    <p className="mt-3 break-words text-xl font-bold text-violet-300">{item.value}</p>
                  </div>
                ))}
              </div>

              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <div className={cardClass}>
                  <p className={labelClass}>Baseline Business</p>
                  <div className="mt-4 space-y-3 text-sm text-slate-300">
                    <p>Total Customers: <strong className="text-white">{simResult.baseline.total_customers.toLocaleString('en-IN')}</strong></p>
                    <p>Total Orders: <strong className="text-white">{simResult.baseline.total_orders.toLocaleString('en-IN')}</strong></p>
                    <p>Average Order Value: <strong className="text-white">{currency(simResult.baseline.average_order_value)}</strong></p>
                  </div>
                </div>

                <div className={cardClass}>
                  <p className={labelClass}>Projected Business</p>
                  <div className="mt-4 space-y-3 text-sm text-slate-300">
                    <p>Estimated Customers: <strong className="text-white">{simResult.projection.estimated_customers.toLocaleString('en-IN')}</strong></p>
                    <p>Estimated Average Order Value: <strong className="text-white">{currency(simResult.projection.estimated_average_order_value)}</strong></p>
                    <p>Revenue Growth: <strong className="text-emerald-300">{simResult.projection.revenue_growth_pct}%</strong></p>
                  </div>
                </div>
              </div>
                            {/* Historical Repeat Purchase Metrics */}
              <div className="rounded-xl border border-cyan-400/20 bg-cyan-500/5 p-5">
                <h4 className="font-semibold text-cyan-200">
                  Historical Repeat Purchase Metrics
                </h4>

                <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                  {[
                    {
                      label: 'Purchasing Customers',
                      value: simResult.baseline.purchasing_customers.toLocaleString('en-IN'),
                    },
                    {
                      label: 'Repeat Customers',
                      value: simResult.baseline.repeat_customers.toLocaleString('en-IN'),
                    },
                    {
                      label: 'Repeat Purchase Rate',
                      value: `${simResult.baseline.historical_repeat_purchase_rate_pct}%`,
                    },
                    {
                      label: 'Average Orders / Customer',
                      value: simResult.baseline.average_orders_per_purchasing_customer.toFixed(2),
                    },
                  ].map(item => (
                    <div key={item.label} className="rounded-lg border border-white/10 bg-[#0b1120] p-4">
                      <p className={labelClass}>{item.label}</p>
                      <p className="mt-2 text-xl font-bold text-cyan-300">{item.value}</p>
                    </div>
                  ))}
                </div>
                <p className="mt-3 text-xs text-slate-400">
                  Historical repeat purchase rate measures customers with at least two transactions.
                  It is not a future retention forecast.
                </p>
              </div>

              {/* Scenario Comparison */}
              <div className={cardClass}>
                <h4 className="font-semibold text-white">Scenario Comparison</h4>
                <p className="mt-1 text-xs text-slate-400">
                  Illustrative scenarios based on the selected business assumptions.
                </p>

                <div className="mt-4 overflow-x-auto">
                  <table className="w-full min-w-[600px] text-left text-sm">
                    <thead className="border-b border-white/10 text-slate-400">
                      <tr>
                        <th className="px-3 py-3">Scenario</th>
                        <th className="px-3 py-3">Customer Growth</th>
                        <th className="px-3 py-3">Retention Improvement</th>
                        <th className="px-3 py-3">AOV Increase</th>
                        <th className="px-3 py-3">Estimated Revenue</th>
                        <th className="px-3 py-3">Revenue Growth</th>
                      </tr>
                    </thead>
                    <tbody>
                      {simResult.scenario_comparison.scenarios.map((scenario: any) => (
                        <tr key={scenario.name} className="border-b border-white/5 text-slate-300">
                          <td className="px-3 py-3 font-semibold text-white">{scenario.name}</td>
                          <td className="px-3 py-3">{scenario.inputs.customer_growth_pct}%</td>
                          <td className="px-3 py-3">{scenario.inputs.retention_improvement_pct}%</td>
                          <td className="px-3 py-3">{scenario.inputs.aov_increase_pct}%</td>
                          <td className="px-3 py-3 font-semibold text-violet-300">
                            {currency(scenario.estimated_revenue)}
                          </td>
                          <td className="px-3 py-3 text-emerald-300">
                            {scenario.revenue_growth_pct}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <p className="mt-3 text-xs text-slate-500">
                  {simResult.scenario_comparison.method}
                </p>
              </div>

              {/* Sensitivity Analysis */}
              <div className={cardClass}>
                <h4 className="font-semibold text-white">Sensitivity Analysis</h4>
                <p className="mt-1 text-xs text-slate-400">
                  Revenue impact when one business driver changes while the other drivers remain at zero.
                </p>

                <div className="mt-4 space-y-4">
                  {simResult.sensitivity_analysis.drivers.map((driver: any) => (
                    <div key={driver.driver}>
                      <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-sm">
                        <span className="text-slate-300">{driver.driver}</span>
                        <span className="font-semibold text-cyan-300">
                          {currency(driver.revenue_impact)}
                        </span>
                      </div>

                      <div className="h-3 overflow-hidden rounded-full bg-white/10">
                        <div
                          className="h-full rounded-full bg-cyan-500"
                          style={{
                            width: `${Math.min(
                              100,
                              Math.abs(driver.revenue_impact) /
                                Math.max(
                                  1,
                                  ...simResult.sensitivity_analysis.drivers.map(
                                    (item: any) => Math.abs(item.revenue_impact)
                                  )
                                ) * 100
                            )}%`,
                          }}
                        />
                      </div>

                      <p className="mt-1 text-xs text-slate-500">
                        Input change: {driver.input_change_pct}%
                      </p>
                    </div>
                  ))}
                </div>

                <p className="mt-3 text-xs text-slate-500">
                  {simResult.sensitivity_analysis.method}
                </p>
              </div>

              <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-5">
                <h4 className="font-semibold text-amber-200">Important Assumptions</h4>
                <p className="mt-2 text-xs text-slate-400">{simResult.simulation_type}</p>
                <ul className="mt-3 list-disc space-y-2 pl-5 text-sm leading-6 text-slate-300">
                  {simResult.assumptions.map((assumption: string, index: number) => (
                    <li key={index}>{assumption}</li>
                  ))}
                </ul>
              </div>
            </>
          )}
        </div>
      )}

      {activePage === 'Customer Experience Analysis' && (
        <div className="mt-6 space-y-6">

          {experienceLoading && (
            <div className="rounded-xl border border-white/10 bg-white/5 p-6 text-slate-300">
              Loading Customer Experience Analysis...
            </div>
          )}

          {experienceError && (
            <div className="rounded-xl border border-rose-400/20 bg-rose-500/5 p-4 text-rose-300">
              {experienceError}
            </div>
          )}

          {experience?.success && (
            <>
              <div className="rounded-xl border border-cyan-400/20 bg-cyan-500/5 p-5">
                <h3 className="text-xl font-semibold text-white">
                  Customer Experience Overview
                </h3>
                <p className="mt-2 text-sm leading-6 text-slate-400">
                  Analysis based on numeric customer review scores.
                  This is not written-feedback or NLP sentiment analysis.
                </p>
              </div>

              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  {
                    label: 'Average Score',
                    value: experience.summary.average_score.toFixed(2),
                    color: 'text-cyan-300',
                  },
                  {
                    label: 'Median Score',
                    value: experience.summary.median_score.toFixed(2),
                    color: 'text-violet-300',
                  },
                  {
                    label: 'Rated Customers',
                    value: experience.summary.rated_customers.toLocaleString(),
                    color: 'text-emerald-300',
                  },
                  {
                    label: 'Low Score Customers',
                    value: `${experience.summary.low_score_customers.toLocaleString()} (${experience.summary.low_score_percentage}%)`,
                    color: 'text-rose-300',
                  },
                ].map((item) => (
                  <div
                    key={item.label}
                    className="rounded-xl border border-white/10 bg-white/[0.04] p-5"
                  >
                    <p className="text-sm text-slate-400">{item.label}</p>
                    <p className={`mt-3 text-2xl font-bold ${item.color}`}>
                      {item.value}
                    </p>
                  </div>
                ))}
              </div>

              <div className="grid gap-6 xl:grid-cols-2">

                {/* Score distribution */}
                <div className="rounded-xl border border-white/10 bg-white/[0.03] p-5">
                  <h3 className="text-lg font-semibold text-white">
                    Experience Score Distribution
                  </h3>

                  <div className="mt-5 space-y-5">
                    {experience.score_distribution.map((item: any) => (
                      <div key={item.band}>
                        <div className="mb-2 flex justify-between gap-3 text-sm">
                          <span className="text-slate-300">{item.band}</span>
                          <span className="text-cyan-300">
                            {item.customers.toLocaleString()} ({item.percentage}%)
                          </span>
                        </div>
                        <div className="h-2.5 overflow-hidden rounded-full bg-white/10">
                          <div
                            className="h-full rounded-full bg-cyan-400"
                            style={{ width: `${item.percentage}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Repeat purchase */}
                <div className="rounded-xl border border-white/10 bg-white/[0.03] p-5">
                  <h3 className="text-lg font-semibold text-white">
                    Repeat Purchase by Score Band
                  </h3>

                  <div className="mt-5 space-y-4">
                    {experience.repeat_purchase_analysis.map((item: any) => (
                      <div
                        key={item.band}
                        className="rounded-lg border border-white/10 bg-white/[0.025] p-4"
                      >
                        <div className="flex justify-between gap-3">
                          <span className="text-sm text-slate-300">
                            {item.band}
                          </span>
                          <span className="font-semibold text-emerald-300">
                            {item.repeat_rate_pct}%
                          </span>
                        </div>
                        <p className="mt-2 text-xs text-slate-500">
                          {item.repeat_customers.toLocaleString()} repeat customers
                          · Average transactions: {item.average_transactions}
                        </p>
                      </div>
                    ))}
                  </div>
                  <p className="mt-3 text-xs text-slate-500">
                    Observed association only; this does not establish causation.
                  </p>
                </div>
              </div>

              {/* Customer tiers */}
              <div className="rounded-xl border border-white/10 bg-white/[0.03] p-5">
                <h3 className="text-lg font-semibold text-white">
                  Customer Tier Analysis
                </h3>

                <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                  {experience.customer_tier_analysis.map((item: any) => (
                    <div
                      key={item.name}
                      className="rounded-lg border border-white/10 bg-white/[0.025] p-4"
                    >
                      <p className="font-semibold text-white">{item.name}</p>
                      <p className="mt-3 text-sm text-slate-400">
                        Customers: {item.customers.toLocaleString()}
                      </p>
                      <p className="mt-2 text-sm text-cyan-300">
                        Average score: {item.average_score}
                      </p>
                      <p className="mt-1 text-sm text-emerald-300">
                        Repeat rate: {item.repeat_rate_pct}%
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Region analysis */}
              <div className="rounded-xl border border-white/10 bg-white/[0.03] p-5">
                <h3 className="text-lg font-semibold text-white">
                  Region Analysis
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  Showing the first 10 regions returned by the analysis.
                </p>

                <div className="mt-4 overflow-x-auto">
                  <table className="w-full min-w-[550px] text-left text-sm">
                    <thead className="text-slate-400">
                      <tr className="border-b border-white/10">
                        <th className="py-3">Region</th>
                        <th className="py-3">Customers</th>
                        <th className="py-3">Average Score</th>
                        <th className="py-3">Repeat Rate</th>
                      </tr>
                    </thead>
                    <tbody>
                      {experience.region_analysis.slice(0, 10).map((item: any) => (
                        <tr
                          key={item.name}
                          className="border-b border-white/5 text-slate-300"
                        >
                          <td className="py-3">{item.name}</td>
                          <td className="py-3">{item.customers.toLocaleString()}</td>
                          <td className="py-3 text-cyan-300">{item.average_score}</td>
                          <td className="py-3 text-emerald-300">
                            {item.repeat_rate_pct}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Recommendations */}
              <div className="rounded-xl border border-cyan-400/20 bg-cyan-500/5 p-5">
                <h3 className="text-lg font-semibold text-white">
                  AI Business Recommendations
                </h3>

                <div className="mt-4 space-y-3">
                  {experience.recommendations.map((item: any, index: number) => (
                    <div
                      key={`${item.title}-${index}`}
                      className="rounded-lg border border-white/10 bg-[#0b1120] p-4"
                    >
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-semibold text-white">
                          {item.title}
                        </span>
                        <span className={`rounded-full px-2 py-1 text-xs ${
                          item.priority === 'High'
                            ? 'bg-rose-500/15 text-rose-300'
                            : 'bg-amber-500/15 text-amber-300'
                        }`}>
                          {item.priority} Priority
                        </span>
                      </div>
                      <p className="mt-2 text-sm leading-6 text-slate-400">
                        {item.description}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      )}


      {activePage === 'AI Business Report Generator' && (
        <div className="mt-6 space-y-6">
          <div className="rounded-xl border border-cyan-400/20 bg-cyan-500/5 p-6">
            <h3 className="text-lg font-semibold text-white">
              Automated Business Performance Report
            </h3>

            <p className="mt-2 text-sm leading-6 text-slate-400">
              Generate a downloadable PDF covering revenue, customer
              behaviour, website engagement, marketing campaigns,
              and prioritized business recommendations.
            </p>

            <button
              onClick={downloadBusinessReport}
              disabled={reportLoading}
              className="mt-5 rounded-lg bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {reportLoading ? 'Generating PDF...' : 'Download PDF Report'}
            </button>

            {reportSuccess && (
              <p className="mt-3 text-sm text-emerald-300">
                {reportSuccess}
              </p>
            )}

            {reportError && (
              <p className="mt-3 text-sm text-rose-300">
                {reportError}
              </p>
            )}
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            {[
              'Executive Summary',
              'Revenue & Sales KPIs',
              'Customer Analytics',
              'Website Engagement',
              'Marketing Campaign Overview',
              'Business Recommendations',
              'Data Limitations',
            ].map((item) => (
              <div
                key={item}
                className="rounded-xl border border-white/10 bg-white/5 p-4"
              >
                <p className="text-sm font-medium text-slate-200">
                  {item}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {error && <p className="mt-4 text-sm text-rose-300">{error}</p>}

      <button onClick={onBack} className="mt-6 rounded-lg border border-white/10 px-4 py-2 text-sm text-slate-300 hover:bg-white/5">
        Back to Dashboard
      </button>
    </section>
  )
}




