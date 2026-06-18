'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Sparkles } from 'lucide-react';

const navLinks = [
  { href: '/', label: '今日简报' },
  { href: '/archive', label: '历史存档' },
  { href: '/brands', label: '品牌发现' },
];

export default function NavBar() {
  const pathname = usePathname();

  return (
    <header className="glass fixed top-0 left-0 right-0 z-50">
      <nav className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2 group">
          <span className="w-8 h-8 rounded-full bg-gradient-to-br from-rose-gold to-beauty-amber flex items-center justify-center">
            <Sparkles className="w-4 h-4 text-white" />
          </span>
          <span className="font-display font-semibold text-[15px] tracking-tight text-warm-black dark:text-warm-100">
            BeautyIQ
          </span>
        </Link>

        {/* Navigation Links */}
        <div className="flex items-center gap-1">
          {navLinks.map((link) => {
            const isActive = pathname === link.href;
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`
                  px-4 py-1.5 rounded-full text-[13px] font-medium
                  transition-all duration-200 ease-out
                  ${isActive
                    ? 'bg-warm-black/[0.06] dark:bg-white/10 text-warm-black dark:text-warm-100'
                    : 'text-warm-600 dark:text-warm-400 hover:text-warm-black dark:hover:text-warm-100 hover:bg-warm-black/[0.03] dark:hover:bg-white/5'
                  }
                `}
              >
                {link.label}
              </Link>
            );
          })}
        </div>

        {/* Right side - date display */}
        <div className="hidden sm:flex items-center text-[12px] text-warm-500 dark:text-warm-400 font-medium">
          {new Date().toLocaleDateString('zh-CN', {
            month: 'long',
            day: 'numeric',
            weekday: 'short',
          })}
        </div>
      </nav>
    </header>
  );
}
