interface StatCardProps {
  title: string
  value: string | number
  icon: string
  trend?: string
  trendUp?: boolean
}

export function StatCard({ title, value, icon, trend, trendUp = true }: StatCardProps) {
  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-500 dark:text-gray-400">{title}</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{value}</p>
          {trend && (
            <p className={`text-sm mt-1 flex items-center gap-1 ${trendUp ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'}`}>
              <span className={trendUp ? 'text-green-600' : 'text-red-600'}>
                {trendUp ? '↑' : '↓'}
              </span>
              {trend}
            </p>
          )}
        </div>
        <div className="w-12 h-12 rounded-xl bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center text-2xl">
          {icon}
        </div>
      </div>
    </div>
  )
}