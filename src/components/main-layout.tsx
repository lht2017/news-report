"use client";

import { useState } from "react";
import { usePathname } from "next/navigation";
import { Navbar } from "@/components/navbar";
import { Sidebar } from "@/components/sidebar";
import { MobileTabbar } from "@/components/mobile-tabbar";
import { MobileSidebar } from "@/components/mobile-sidebar";
import { FlashNewsBar } from "@/components/flash-news-bar";
import { useIsMobile } from "@/hooks/use-media-query";
import { cn } from "@/lib/utils";

export function MainLayout({ children }: { children: React.ReactNode }) {
  const isMobile = useIsMobile();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const pathname = usePathname();

  const toggleSidebar = () => setSidebarCollapsed(!sidebarCollapsed);
  const toggleMobileSidebar = () => setMobileSidebarOpen(!mobileSidebarOpen);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <Navbar onMenuClick={toggleMobileSidebar} isMobile={isMobile} />

      {!isMobile && (
        <Sidebar isCollapsed={sidebarCollapsed} onToggle={toggleSidebar} />
      )}

      {isMobile && (
        <MobileSidebar
          open={mobileSidebarOpen}
          onOpenChange={setMobileSidebarOpen}
        />
      )}

      {!isMobile && <FlashNewsBar />}

      <main
        className={cn(
          "pt-14 transition-all duration-300 lg:pt-16",
          !isMobile && [
            sidebarCollapsed
              ? "pl-16"
              : "pl-60",
            "xl:pr-[280px]",
          ],
          isMobile && [
            "pb-14",
            "safe-area-bottom"
          ]
        )}
      >
        <div className="min-h-[calc(100vh-56px)] lg:min-h-[calc(100vh-64px)]">
          <div className="container-max">
            {children}
          </div>
        </div>
      </main>

      {isMobile && <MobileTabbar />}
    </div>
  );
}
