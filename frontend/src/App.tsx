import ConnectedAnalyticsPages from './ConnectedAnalyticsPages';

import { useEffect, useState } from 'react'
import axios from 'axios'
import {
  Activity,
  Bot,
  BrainCircuit,
  LayoutDashboard,
  Menu,
  Search,
  ShoppingCart,
  Users,
  Wallet,
  Zap,
  Target,
  TrendingUp,
  X,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  Database,
  FileText,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  BarChart,
  Bar,
} from 'recharts'

const API_BASE_URL = 'http://127.0.0.1:8000/api/v1'

interface DashboardSummary {
  project: string
  status: string
  message: string
  generated_at: string
  kpis: {
    total_customers: number
    total_transactions: number
    total_revenue: number
    historical_purchase_rate: number
    labeled_customers: number
  }
  customer_tiers: {
    name: string
    customers: number
  }[]
  monthly_revenue: {
    month: string
    revenue: number
  }[]
  modules: string[]
}

interface AgentActivitySummary {
  status?: string
  generated_at?: string
  workflow_configured?: boolean
  execution_tracking_enabled?: boolean
  message?: string
  agents?: {
    name?: string
    status?: string
    execution_count?: number
  }[]
  events?: Record<string, any>[]
}

interface PredictionResponse {
  status: string
  result: {
    purchase_probability: number
    purchase_prediction: number
    classification_threshold: number
    model: string
    raw_features: number
    processed_features: number
  }
}

interface PurchaseDefaultsResponse {
  status: string
  source: string
  defaults: Record<string, string | number>
}

interface PredictionResponse {
  status: string
  result: {
    purchase_probability: number
    purchase_prediction: number
    classification_threshold: number
    model: string
    raw_features: number
    processed_features: number
  }
}

interface PurchaseDefaultsResponse {
  status: string
  source: string
  defaults: Record<string, string | number>
}


const navItems = [
  { label: 'Executive Dashboard', icon: LayoutDashboard },
  { label: 'Customer Segmentation', icon: Users },
  { label: 'AI Business Recommendations', icon: Target },
  { label: 'What-If Business Simulator', icon: TrendingUp },
  { label: 'AI Business Report Generator', icon: FileText },
 
  { label: 'Customer Experience Analysis', icon: Activity },
  { label: 'Customer 360', icon: Users },
  { label: 'Sales Analytics', icon: Wallet },
  { label: 'Purchase Prediction', icon: Target },
  { label: 'Churn Intelligence', icon: Activity },
  { label: 'Customer Lifetime Value', icon: TrendingUp },
  { label: 'Revenue Forecasting', icon: ShoppingCart },
  { label: 'Marketing Intelligence', icon: Zap },
  { label: 'AI Growth Chat', icon: BrainCircuit },
  { label: 'Agent Activity', icon: Bot },
]

const featureNames = [
  'age',
  'country_code',
  'region',
  'customer_tenure_days',
  'customer_tenure_band',
  'loyalty_score',
  'email_open_rate',
  'discount_usage_rate',
  'avg_review_score',
  'customer_tier',
  'credit_limit',
  'session_count',
  'average_session_duration',
  'total_session_duration',
  'average_pages_viewed',
  'total_pages_viewed',
  'average_cart_additions',
  'total_cart_additions',
  'bounce_rate',
  'cart_addition_rate',
  'pages_per_session',
  'transaction_count',
  'total_order_value',
  'average_order_value',
  'total_items',
  'average_items',
  'discount_rate',
  'high_value_transaction_rate',
  'value_per_transaction',
  'items_per_transaction',
  'loyalty_value_interaction',
  'order_value_credit_limit_ratio',
  'session_geo_region_count',
  'average_income',
  'average_urban_ratio',
  'average_internet_penetration',
  'unique_campaigns_seen',
  'campaign_session_count',
  'unique_campaign_types_seen',
  'signup_year',
  'signup_month',
  'signup_dayofweek',
] as const

const numericFeatures = new Set<string>(
  featureNames.filter(name =>
    ![
      'country_code',
      'region',
      'customer_tenure_band',
      'customer_tier',
    ].includes(name),
  ),
)

const numberFormat = new Intl.NumberFormat('en-IN', {
  maximumFractionDigits: 2,
})

const currencyFormat = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 2,
})

function formatNumber(value: number | undefined) {
  return value === undefined ? 'â€”' : numberFormat.format(value)
}

function formatCurrency(value: number | undefined) {
  return value === undefined ? 'â€”' : currencyFormat.format(value)
}

function formatMonth(value: string) {
  const [year, month] = value.split('-')
  const date = new Date(Number(year), Number(month) - 1, 1)

  return date.toLocaleDateString('en-IN', {
    month: 'short',
    year: '2-digit',
  })
}

function App() {
  const [activePage, setActivePage] = useState('Executive Dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [search, setSearch] = useState('')
  const [refresh, setRefresh] = useState(0)

  const [dashboard, setDashboard] =
    useState<DashboardSummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [apiError, setApiError] = useState('')
  const [agentActivitySummary, setAgentActivitySummary] =
  useState<AgentActivitySummary | null>(null)

 const [agentActivityLoading, setAgentActivityLoading] =
   useState(true)

 const [agentActivityError, setAgentActivityError] =
   useState('')

  const [customerFeatures, setCustomerFeatures] =
    useState<Record<string, string>>(
      Object.fromEntries(featureNames.map(name => [name, ''])),
    )
    // LOAD PURCHASE DEFAULTS
useEffect(() => {
  let cancelled = false

  async function loadPurchaseDefaults() {
    try {
      const response = await axios.get<PurchaseDefaultsResponse>(
        `${API_BASE_URL}/purchase/defaults`,
      )

      if (!cancelled && response.data.status === 'success') {
        const defaults = Object.fromEntries(
          featureNames.map(name => [
            name,
            String(response.data.defaults[name] ?? ''),
          ]),
        )

        setCustomerFeatures(defaults)
      }
    } catch (error) {
      console.error('Could not load purchase defaults:', error)
    }
  }

  loadPurchaseDefaults()

  return () => {
    cancelled = true
  }
}, [])


  const [prediction, setPrediction] =
    useState<PredictionResponse['result'] | null>(null)
  const [predictionLoading, setPredictionLoading] = useState(false)
  const [predictionError, setPredictionError] = useState('')

  useEffect(() => {
    let cancelled = false

    async function loadDashboard() {
      setLoading(true)
      setApiError('')

      try {
        const response = await axios.get<DashboardSummary>(
          `${API_BASE_URL}/dashboard/summary`,
          {
            params: { refresh: refresh > 0 },
          },
        )

        if (!cancelled) {
          setDashboard(response.data)
        }
      } catch {
        if (!cancelled) {
          setApiError(
            'Dashboard data load nahi hua. Check karein ki FastAPI backend port 8000 par run ho raha hai.',
          )
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    void loadDashboard()

    return () => {
      cancelled = true
    }
  }, [refresh])

  const visibleNav = navItems.filter(item =>
    item.label.toLowerCase().includes(search.toLowerCase()),
  )
  useEffect(() => {
  let cancelled = false

  async function loadAgentActivity() {
    setAgentActivityLoading(true)
    setAgentActivityError('')

    try {
      const response = await axios.get<AgentActivitySummary>(
        `${API_BASE_URL}/agents/activity`
      )

      if (!cancelled) {
        setAgentActivitySummary(response.data)
      }
    } catch (error: any) {
      if (!cancelled) {
        setAgentActivitySummary(null)
        setAgentActivityError(
          error?.response?.data?.detail ??
          error?.message ??
          'Agent Activity API connection failed.'
        )
      }
    } finally {
      if (!cancelled) {
        setAgentActivityLoading(false)
      }
    }
  }

  void loadAgentActivity()

  return () => {
    cancelled = true
  }
}, [refresh])

  const revenueData = (dashboard?.monthly_revenue ?? []).map(item => ({
    month: formatMonth(item.month),
    revenue: item.revenue,
  }))

  const tiers = dashboard?.customer_tiers ?? []
  const tierTotal = tiers.reduce(
    (total, tier) => total + tier.customers,
    0,
  )

  const segmentData = tiers.map(tier => ({
    name: tier.name,
    customers: tier.customers,
    percentage: tierTotal
      ? Number(((tier.customers / tierTotal) * 100).toFixed(1))
      : 0,
  }))

  async function submitPrediction(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setPrediction(null)
    setPredictionError('')

    const missing = featureNames.filter(
      name => customerFeatures[name].trim() === '',
    )

    if (missing.length > 0) {
      setPredictionError(
        `Please fill all 42 required fields. Missing ${missing.length}: ${missing.slice(0, 5).join(', ')}${missing.length > 5 ? ', ...' : ''}`,
      )
      return
    }

    const features: Record<string, string | number> = {}

    for (const name of featureNames) {
      const value = customerFeatures[name].trim()

      if (numericFeatures.has(name)) {
        const numericValue = Number(value)

        if (!Number.isFinite(numericValue)) {
          setPredictionError(`${name} mein valid numeric value enter karein.`)
          return
        }

        features[name] = numericValue
      } else {
        features[name] = value
      }
    }

    setPredictionLoading(true)

    try {
      const response = await axios.post<PredictionResponse>(
        `${API_BASE_URL}/purchase/predict`,
        { customer_features: features },
      )

      setPrediction(response.data.result)
    } catch (error: unknown) {
      if (axios.isAxiosError(error)) {
        const detail = error.response?.data?.detail
        setPredictionError(
          typeof detail === 'string'
            ? detail
            : 'Prediction request fail hui. Backend logs aur input feature formats check karein.',
        )
      } else {
        setPredictionError('Prediction request complete nahi ho saki.')
      }
    } finally {
      setPredictionLoading(false)
    }
  }

  function updateFeature(name: string, value: string) {
    setCustomerFeatures(previous => ({
      ...previous,
      [name]: value,
    }))
  }

  const isDashboard = activePage === 'Executive Dashboard'

  return (
    <div className="min-h-screen bg-[#090d18] text-slate-100">
      {sidebarOpen && (
        <button
          aria-label="Close menu overlay"
          className="fixed inset-0 z-30 bg-black/60 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-[258px] flex-col border-r border-white/[0.07] bg-[#0d1220] transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        } lg:translate-x-0`}
      >
        <div className="flex h-[76px] items-center gap-3 border-b border-white/[0.07] px-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-indigo-600 shadow-lg shadow-indigo-900/30">
            <BrainCircuit size={23} />
          </div>
          <div>
            <h1 className="text-sm font-bold tracking-wide">GrowthMind AI</h1>
            <p className="mt-1 text-[10px] text-slate-500">
              Growth Intelligence Platform
            </p>
          </div>
          <button
            className="ml-auto text-slate-400 lg:hidden"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={18} />
          </button>
        </div>

        <div className="px-4 pb-3 pt-5">
          <label className="flex items-center gap-2 rounded-lg border border-white/[0.07] bg-white/[0.025] px-3 py-2.5">
            <Search size={15} className="shrink-0 text-slate-500" />
            <input
              value={search}
              onChange={event => setSearch(event.target.value)}
              placeholder="Search pages..."
              className="w-full bg-transparent text-xs outline-none placeholder:text-slate-600"
            />
          </label>
        </div>

        <div className="px-5 pb-2 pt-3 text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-600">
          Workspace
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3">
          {visibleNav.map(item => {
            const Icon = item.icon
            const active = activePage === item.label

            return (
              <button
                key={item.label}
                onClick={() => {
                  setActivePage(item.label)
                  setSidebarOpen(false)
                }}
                className={`flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-xs transition ${
                  active
                    ? 'border border-violet-400/15 bg-violet-500/10 font-semibold text-violet-200'
                    : 'text-slate-400 hover:bg-white/[0.035] hover:text-slate-200'
                }`}
              >
                <Icon size={17} />
                <span>{item.label}</span>
                {active && (
                  <span className="ml-auto h-1.5 w-1.5 rounded-full bg-violet-400" />
                )}
              </button>
            )
          })}
        </nav>

        <div className="m-4 rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
          <div className="flex items-center gap-2">
            <span
              className={`h-2 w-2 rounded-full ${
                dashboard ? 'bg-emerald-400' : 'bg-amber-400'
              }`}
            />
            <span className="text-[11px] font-medium text-slate-300">
              Backend connection
            </span>
          </div>
          <p className="mt-2 text-[10px] text-slate-500">
            {loading
              ? 'Loading data...'
              : dashboard
                ? 'Dashboard API connected'
                : 'Connection unavailable'}
          </p>
        </div>
      </aside>

      <main className="min-h-screen lg:pl-[258px]">
        <header className="sticky top-0 z-20 flex h-[76px] items-center justify-between border-b border-white/[0.07] bg-[#090d18]/95 px-5 backdrop-blur-xl sm:px-8">
          <div className="flex items-center gap-3">
            <button
              className="text-slate-400 lg:hidden"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={21} />
            </button>
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.14em] text-violet-300">
                GrowthMind AI / Workspace
              </p>
              <h2 className="mt-1 text-base font-semibold">
                {activePage}
              </h2>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 rounded-lg border border-white/[0.07] bg-white/[0.025] px-3 py-2 sm:flex">
              <span
                className={`h-2 w-2 rounded-full ${
                  dashboard ? 'bg-emerald-400' : 'bg-amber-400'
                }`}
              />
              <span className="text-[10px] text-slate-400">
                {loading ? 'Loading' : dashboard ? 'API Connected' : 'Offline'}
              </span>
            </div>
            <button
              onClick={() => setRefresh(value => value + 1)}
              disabled={loading}
              className="flex items-center gap-2 rounded-lg border border-violet-400/20 bg-violet-500/10 px-3 py-2.5 text-xs font-semibold text-violet-200 transition hover:bg-violet-500/20 disabled:opacity-50 sm:px-4"
            >
              <RefreshCw
                size={14}
                className={loading ? 'animate-spin' : ''}
              />
              <span className="hidden sm:inline">
                {loading ? 'Loading...' : 'Refresh'}
              </span>
            </button>
          </div>
        </header>

        <div className="mx-auto max-w-[1600px] px-5 py-7 sm:px-8">
          <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <h2 className="text-xl font-bold tracking-tight sm:text-2xl">
                {isDashboard ? 'Executive Overview' : activePage}
              </h2>
              <p className="mt-2 text-xs text-slate-400 sm:text-sm">
                {isDashboard
                  ? 'Actual e-commerce metrics from your project dataset.'
                  : `Explore ${activePage.toLowerCase()} insights and intelligence.`}
              </p>
            </div>
            {dashboard && (
              <div className="flex items-center gap-2 text-[10px] text-slate-500">
                <Database size={14} />
                <span>
                  Data updated{' '}
                  {new Date(dashboard.generated_at).toLocaleString('en-IN')}
                </span>
              </div>
            )}
          </div>

          {apiError && (
            <div className="mb-6 flex items-start gap-3 rounded-xl border border-rose-400/20 bg-rose-500/[0.07] p-4 text-sm text-rose-200">
              <AlertCircle size={18} className="mt-0.5 shrink-0" />
              <div>
                <p className="font-semibold">Dashboard API error</p>
                <p className="mt-1 text-xs text-rose-200/80">{apiError}</p>
                <button
                  onClick={() => setRefresh(value => value + 1)}
                  className="mt-3 rounded-lg border border-rose-300/20 px-3 py-1.5 text-xs hover:bg-rose-400/10"
                >
                  Try again
                </button>
              </div>
            </div>
          )}

          {isDashboard && (
            <>
              <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  {
                    label: 'Total Customers',
                    value: formatNumber(dashboard?.kpis.total_customers),
                    icon: Users,
                    color: 'violet',
                    note: 'Unique customer records',
                  },
                  {
                    label: 'Total Transactions',
                    value: formatNumber(dashboard?.kpis.total_transactions),
                    icon: ShoppingCart,
                    color: 'cyan',
                    note: 'Unique transaction records',
                  },
                  {
                    label: 'Total Revenue',
                    value: formatCurrency(dashboard?.kpis.total_revenue),
                    icon: Wallet,
                    color: 'emerald',
                    note: 'Sum of transaction values',
                  },
                  {
                    label: 'Historical Purchase Rate',
                    value:
                      dashboard
                        ? `${dashboard.kpis.historical_purchase_rate}%`
                        : 'â€”',
                    icon: Target,
                    color: 'amber',
                    note: dashboard
                      ? `${formatNumber(dashboard.kpis.labeled_customers)} labeled customers`
                      : 'Training dataset',
                  },
                ].map((kpi, index) => {
                  const Icon = kpi.icon
                  const colorMap: Record<string, string> = {
                    violet: 'bg-violet-500/15 text-violet-300',
                    cyan: 'bg-cyan-500/15 text-cyan-300',
                    emerald: 'bg-emerald-500/15 text-emerald-300',
                    amber: 'bg-amber-500/15 text-amber-300',
                  }

                  return (
                    <section
                      key={kpi.label}
                      className="rounded-xl border border-white/[0.07] bg-[#101625] p-5 transition hover:border-white/[0.12]"
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-xs text-slate-400">{kpi.label}</p>
                        <span
                          className={`flex h-9 w-9 items-center justify-center rounded-lg ${colorMap[kpi.color]}`}
                        >
                          <Icon size={18} />
                        </span>
                      </div>
                      <p className="mt-4 break-words text-2xl font-bold tracking-tight">
                        {loading && !dashboard ? '...' : kpi.value}
                      </p>
                      <p className="mt-2 text-[10px] text-slate-500">
                        {kpi.note}
                      </p>
                      {index === 3 && (
                        <p className="mt-2 text-[10px] text-slate-600">
                          Historical label rate, not model propensity
                        </p>
                      )}
                    </section>
                  )
                })}
              </div>

              <div className="mb-6 grid grid-cols-1 gap-5 xl:grid-cols-3">
                <section className="rounded-xl border border-white/[0.07] bg-[#101625] p-5 xl:col-span-2">
                  <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <h3 className="text-sm font-semibold">
                        Monthly Revenue
                      </h3>
                      <p className="mt-1 text-[11px] text-slate-500">
                        Revenue aggregated from transactions.csv
                      </p>
                    </div>
                    <span className="rounded-lg border border-violet-400/15 bg-violet-500/10 px-3 py-2 text-xs font-semibold text-violet-200">
                      {dashboard
                        ? formatCurrency(
                            dashboard.kpis.total_revenue,
                          )
                        : 'â€”'}
                    </span>
                  </div>

                  <div className="h-[280px] w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart
                        data={revenueData}
                        margin={{ top: 12, right: 8, left: 5, bottom: 0 }}
                      >
                        <defs>
                          <linearGradient
                            id="revenueFill"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="0%"
                              stopColor="#8b5cf6"
                              stopOpacity={0.32}
                            />
                            <stop
                              offset="95%"
                              stopColor="#8b5cf6"
                              stopOpacity={0}
                            />
                          </linearGradient>
                        </defs>
                        <CartesianGrid
                          stroke="#ffffff0b"
                          vertical={false}
                        />
                        <XAxis
                          dataKey="month"
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: '#64748b', fontSize: 11 }}
                          dy={10}
                        />
                        <YAxis
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: '#64748b', fontSize: 10 }}
                          tickFormatter={value =>
                            `â‚¹${(Number(value) / 100000).toFixed(0)}L`
                          }
                          width={50}
                        />
                        <Tooltip
                          contentStyle={{
                            background: '#111827',
                            border: '1px solid #334155',
                            borderRadius: 8,
                            fontSize: 11,
                          }}
                          formatter={value => [
                            formatCurrency(Number(value)),
                            'Revenue',
                          ]}
                        />
                        <Area
                          type="monotone"
                          dataKey="revenue"
                          stroke="#a78bfa"
                          strokeWidth={2.5}
                          fill="url(#revenueFill)"
                          activeDot={{ r: 5, fill: '#a78bfa' }}
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </section>

                <section className="rounded-xl border border-white/[0.07] bg-[#101625] p-5">
                  <div className="mb-4">
                    <h3 className="text-sm font-semibold">
                      Customer Tier Distribution
                    </h3>
                    <p className="mt-1 text-[11px] text-slate-500">
                      Actual customer counts from customers.csv
                    </p>
                  </div>

                  <div className="h-[230px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={segmentData}
                        layout="vertical"
                        margin={{ top: 0, right: 8, left: 0, bottom: 0 }}
                      >
                        <CartesianGrid
                          stroke="#ffffff0b"
                          horizontal={false}
                        />
                        <XAxis
                          type="number"
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: '#64748b', fontSize: 10 }}
                          tickFormatter={value =>
                            numberFormat.format(Number(value))
                          }
                        />
                        <YAxis
                          type="category"
                          dataKey="name"
                          width={72}
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: '#94a3b8', fontSize: 10 }}
                        />
                        <Tooltip
                          contentStyle={{
                            background: '#111827',
                            border: '1px solid #334155',
                            borderRadius: 8,
                            fontSize: 11,
                          }}
                          formatter={value => [
                            numberFormat.format(Number(value)),
                            'Customers',
                          ]}
                        />
                        <Bar
                          dataKey="customers"
                          fill="#8b5cf6"
                          radius={[0, 5, 5, 0]}
                          barSize={19}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>

                  <div className="mt-4 space-y-3 border-t border-white/[0.07] pt-4">
                    {segmentData.map((tier, index) => (
                      <div
                        key={tier.name}
                        className="flex items-center justify-between text-[11px]"
                      >
                        <span className="flex items-center gap-2 text-slate-400">
                          <span
                            className={`h-2 w-2 rounded-full ${
                              [
                                'bg-violet-400',
                                'bg-cyan-400',
                                'bg-amber-400',
                                'bg-emerald-400',
                              ][index % 4]
                            }`}
                          />
                          {tier.name}
                        </span>
                        <span className="font-semibold text-slate-200">
                          {formatNumber(tier.customers)}
                          <span className="ml-2 text-slate-500">
                            ({tier.percentage}%)
                          </span>
                        </span>
                      </div>
                    ))}
                  </div>
                </section>
              </div>

              <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
                <section className="rounded-xl border border-white/[0.07] bg-[#101625] p-5">
                  <div className="mb-5 flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-semibold">
                        Backend Data Status
                      </h3>
                      <p className="mt-1 text-[11px] text-slate-500">
                        Live response from the dashboard endpoint
                      </p>
                    </div>
                    <Database size={18} className="text-violet-300" />
                  </div>

                  <div className="flex items-start gap-3 rounded-lg border border-white/[0.06] bg-white/[0.02] p-4">
                    {dashboard ? (
                      <CheckCircle2
                        size={19}
                        className="mt-0.5 text-emerald-300"
                      />
                    ) : (
                      <AlertCircle
                        size={19}
                        className="mt-0.5 text-amber-300"
                      />
                    )}
                    <div>
                      <p className="text-xs font-semibold">
                        {dashboard
                          ? 'Dataset metrics loaded'
                          : loading
                            ? 'Connecting to backend'
                            : 'Data unavailable'}
                      </p>
                      <p className="mt-2 text-[11px] leading-5 text-slate-400">
                        {dashboard?.message ??
                          'The backend has not returned dashboard data yet.'}
                      </p>
                      {dashboard && (
                        <p className="mt-2 text-[10px] text-slate-600">
                          Generated at:{' '}
                          {new Date(
                            dashboard.generated_at,
                          ).toLocaleString('en-IN')}
                        </p>
                      )}
                    </div>
                  </div>

                  <div className="mt-4 grid grid-cols-2 gap-3">
                    <div className="rounded-lg bg-white/[0.025] p-3">
                      <p className="text-[10px] text-slate-500">
                        Training labels
                      </p>
                      <p className="mt-2 text-lg font-semibold">
                        {formatNumber(
                          dashboard?.kpis.labeled_customers,
                        )}
                      </p>
                    </div>
                    <div className="rounded-lg bg-white/[0.025] p-3">
                      <p className="text-[10px] text-slate-500">
                        Data modules
                      </p>
                      <p className="mt-2 text-lg font-semibold">
                        {dashboard?.modules.length ?? 'â€”'}
                      </p>
                    </div>
                  </div>
                </section>

                <section className="rounded-xl border border-white/[0.07] bg-[#101625] p-5">
                  <div className="mb-5 flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-semibold">
                        Agent Activity
                      </h3>
                      <p className="mt-1 text-[11px] text-slate-500">
                        Workflow telemetry connection status
                      </p>
                    </div>
                    <Bot size={18} className="text-violet-300" />
                  </div>

                  {agentActivityLoading ? (
  <div className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-4">
    <p className="text-xs text-slate-400">
      Checking Agent Activity API...
    </p>
  </div>
) : agentActivityError ? (
  <div className="rounded-lg border border-rose-300/10 bg-rose-400/[0.04] p-4">
    <p className="text-xs font-semibold text-rose-300">
      Agent Activity API unavailable
    </p>
    <p className="mt-2 text-[11px] text-slate-400">
      {agentActivityError}
    </p>
  </div>
) : agentActivitySummary?.status === 'success' ? (
  <div className="rounded-lg border border-emerald-300/10 bg-emerald-400/[0.035] p-4">
    <div className="flex items-center gap-2">
      <CheckCircle2 size={17} className="text-emerald-300" />
      <p className="text-xs font-semibold text-emerald-300">
        Agent Activity API Connected
      </p>
    </div>

    <div className="mt-4 grid grid-cols-3 gap-2">
      <div className="rounded-lg bg-white/[0.04] p-3">
        <p className="text-[10px] text-slate-400">Total Agents</p>
        <p className="mt-1 text-xl font-semibold text-white">
          {agentActivitySummary.agents?.length ?? 0}
        </p>
      </div>

      <div className="rounded-lg bg-white/[0.04] p-3">
        <p className="text-[10px] text-slate-400">Successful</p>
        <p className="mt-1 text-xl font-semibold text-emerald-300">
          {agentActivitySummary.agents?.filter(
            agent => agent.status === 'success'
          ).length ?? 0}
        </p>
      </div>

      <div className="rounded-lg bg-white/[0.04] p-3">
        <p className="text-[10px] text-slate-400">Events</p>
        <p className="mt-1 text-xl font-semibold text-white">
          {agentActivitySummary.events?.length ?? 0}
        </p>
      </div>
    </div>

    <div className="mt-4 space-y-2">
      {agentActivitySummary.agents?.map((agent, index) => (
        <div
          key={`${agent.name}-${index}`}
          className="flex items-center justify-between gap-2 text-[11px]"
        >
          <span className="text-slate-300">
            {agent.name ?? `Agent ${index + 1}`}
          </span>
          <span className={
            agent.status === 'success'
              ? 'text-emerald-300'
              : 'text-amber-300'
          }>
            {agent.status ?? 'Unknown'}
          </span>
        </div>
      ))}
    </div>

    <p className="mt-3 text-[10px] text-slate-500">
      Last checked:{' '}
      {agentActivitySummary.generated_at
        ? new Date(agentActivitySummary.generated_at).toLocaleString('en-IN')
        : 'Unavailable'}
    </p>
  </div>
) : (
  <div className="rounded-lg border border-amber-300/10 bg-amber-400/[0.035] p-4">
    <p className="text-xs text-amber-300">
      Agent Activity data is unavailable.
    </p>
  </div>
)}
                  

                  <button
                    onClick={() => setActivePage('Agent Activity')}
                    className="mt-4 rounded-lg border border-violet-400/15 bg-violet-500/10 px-3 py-2 text-xs font-medium text-violet-200 hover:bg-violet-500/20"
                  >
                    View agent activity page
                  </button>
                </section>
              </div>
            </>
          )}

          {activePage === 'Purchase Prediction' && (
            <section className="rounded-xl border border-white/[0.07] bg-[#101625] p-5 sm:p-7">
              <div className="mb-6">
                <h3 className="text-base font-semibold">
                  Purchase Prediction â€” XGBoost
                </h3>
                
<p className="mt-2 max-w-3xl text-xs leading-5 text-slate-400">
  The 42 required features are automatically populated using
  training-derived default values. You can review and edit
  any value before running the XGBoost prediction.232
</p>

              </div>

              <form onSubmit={submitPrediction}>
                <div className="mb-5 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
                  {featureNames.map(name => (
                    <label key={name} className="block">
                      <span className="mb-2 block text-[11px] font-medium text-slate-300">
                        {name.replaceAll('_', ' ')}
                        <span className="ml-1 text-rose-300">*</span>
                      </span>
                      <input
                        required
                        type={numericFeatures.has(name) ? 'number' : 'text'}
                        step={
                          numericFeatures.has(name) ? 'any' : undefined
                        }
                        value={customerFeatures[name]}
                        onChange={event =>
                          updateFeature(name, event.target.value)
                        }
                        placeholder={
                          numericFeatures.has(name)
                            ? 'Enter numeric value'
                            : 'Enter original category'
                        }
                        className="w-full rounded-lg border border-white/[0.09] bg-[#0b1120] px-3 py-2.5 text-xs text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-violet-400/50"
                      />
                    </label>
                  ))}
                </div>

                {predictionError && (
                  <div className="mb-4 flex items-start gap-2 rounded-lg border border-rose-400/20 bg-rose-500/[0.06] p-3 text-xs text-rose-200">
                    <AlertCircle size={16} className="mt-0.5 shrink-0" />
                    <span>{predictionError}</span>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={predictionLoading}
                  className="flex items-center gap-2 rounded-lg bg-violet-600 px-5 py-3 text-xs font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {predictionLoading ? (
                    <LoaderCircle size={16} className="animate-spin" />
                  ) : (
                    <Target size={16} />
                  )}
                  {predictionLoading
                    ? 'Predicting...'
                    : 'Run Purchase Prediction'}
                </button>
              </form>

              {prediction && (
                <div className="mt-7 rounded-xl border border-emerald-400/20 bg-emerald-500/[0.045] p-5">
                  <div className="flex items-center gap-2">
                    <CheckCircle2
                      size={19}
                      className="text-emerald-300"
                    />
                    <h4 className="text-sm font-semibold">
                      Model prediction received
                    </h4>
                  </div>

                  <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                    <div className="rounded-lg bg-white/[0.035] p-4">
                      <p className="text-[10px] text-slate-400">
                        Purchase probability
                      </p>
                      <p className="mt-2 text-2xl font-bold">
                        {(prediction.purchase_probability * 100).toFixed(2)}%
                      </p>
                    </div>
                    <div className="rounded-lg bg-white/[0.035] p-4">
                      <p className="text-[10px] text-slate-400">
                        Predicted class
                      </p>
                      <p className="mt-2 text-xl font-bold">
                        {prediction.purchase_prediction === 1
                          ? 'Purchase'
                          : 'No purchase'}
                      </p>
                    </div>
                    <div className="rounded-lg bg-white/[0.035] p-4">
                      <p className="text-[10px] text-slate-400">
                        Classification threshold
                      </p>
                      <p className="mt-2 text-xl font-bold">
                        {(prediction.classification_threshold * 100).toFixed(1)}%
                      </p>
                    </div>
                    <div className="rounded-lg bg-white/[0.035] p-4">
                      <p className="text-[10px] text-slate-400">
                        Processed features
                      </p>
                      <p className="mt-2 text-xl font-bold">
                        {prediction.processed_features}
                      </p>
                    </div>
                  </div>

                  <p className="mt-4 text-[10px] text-slate-500">
                    Model: {prediction.model} Â· Raw features:{' '}
                    {prediction.raw_features}
                  </p>
                </div>
              )}
            </section>
          )}

          {!isDashboard && activePage !== 'Purchase Prediction' && (
            <ConnectedAnalyticsPages
              activePage={activePage}
              onBack={() => setActivePage('Executive Dashboard')}
            />
          )}

          <footer className="mt-7 flex flex-col justify-between gap-2 border-t border-white/[0.06] py-5 text-[10px] text-slate-600 sm:flex-row">
            <span>
              Â© 2026 GrowthMind AI Â· Agentic E-Commerce Growth Intelligence
            </span>
            <span>
              {dashboard
                ? `Backend data Â· Refresh #${refresh}`
                : 'Waiting for backend data'}
            </span>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App


