import type { Metadata } from 'next';
import '@/styles/globals.css';
import NavBar from '@/components/NavBar';

export const metadata: Metadata = {
  title: '美妆行业每日智能简报 | BeautyIQ',
  description: '基于AI驱动的美妆行业情报平台，每日追踪品牌动态、消费趋势、社交热点',
  keywords: ['美妆', '行业分析', '品牌监测', '消费趋势', '社交媒体', '智能简报'],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
        <link rel="icon" href="/favicon.ico" />
      </head>
      <body className="bg-warm-white dark:bg-warm-black min-h-screen antialiased">
        <NavBar />

        <main className="pt-14">
          {children}
        </main>

        {/* Footer */}
        <footer className="border-t border-warm-200/50 dark:border-warm-800/50 mt-section">
          <div className="max-w-7xl mx-auto px-6 py-12">
            <div className="flex flex-col md:flex-row items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <span className="font-display font-semibold text-[14px] gradient-text">
                  BeautyIQ
                </span>
                <span className="text-[12px] text-warm-400 dark:text-warm-500">
                  美妆行业智能情报平台
                </span>
              </div>
              <div className="flex items-center gap-6 text-[12px] text-warm-400 dark:text-warm-500">
                <span>数据每日自动更新</span>
                <span>·</span>
                <span>覆盖 200+ 品牌</span>
                <span>·</span>
                <span>AI 驱动分析</span>
              </div>
              <p className="text-[11px] text-warm-300 dark:text-warm-600">
                © 2024 BeautyIQ. All rights reserved.
              </p>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
