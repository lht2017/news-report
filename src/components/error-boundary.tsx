"use client";

import { Component, ReactNode } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: ReactNode;
  onError?: (error: Error, errorInfo: React.ErrorInfo) => void;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  errorInfo: React.ErrorInfo | null;
}

class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error, errorInfo: null };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo): void {
    this.setState({ hasError: true, error, errorInfo });
    if (this.props.onError) {
      this.props.onError(error, errorInfo);
    }
  }

  handleRetry = () => {
    this.setState({ hasError: false, error: null, errorInfo: null });
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="flex min-h-[50vh] flex-col items-center justify-center p-8">
          <AlertTriangle className="mb-4 h-16 w-16 text-warning-500" />
          <h2 className="mb-2 text-lg font-semibold text-gray-900 dark:text-gray-100">
            页面加载失败
          </h2>
          <p className="mb-4 text-sm text-gray-500 dark:text-gray-400">
            {this.state.error?.message || "发生了未知错误，请稍后重试"}
          </p>
          <div className="flex gap-3">
            <Button
              onClick={() => this.handleRetry()}
              className="gap-2"
            >
              <RefreshCw className="h-4 w-4" />
              重试
            </Button>
            <Button
              variant="outline"
              onClick={() => (window.location.href = "/")}
            >
              返回首页
            </Button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export function PageError({ 
  message = "页面加载失败", 
  onRetry 
}: { 
  message?: string; 
  onRetry?: () => void;
}) {
  return (
    <div className="flex min-h-[50vh] flex-col items-center justify-center p-8">
      <div className="text-center">
        <AlertTriangle className="mx-auto mb-4 h-16 w-16 text-warning-500" />
        <h2 className="mb-2 text-lg font-semibold text-gray-900 dark:text-gray-100">
          {message}
        </h2>
        {onRetry && (
          <Button onClick={onRetry} className="mt-4 gap-2">
            <RefreshCw className="h-4 w-4" />
            重试
          </Button>
        )}
      </div>
    </div>
  );
}

export function LoadingError({ message = "加载失败" }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-gray-500 dark:text-gray-400">
      <AlertTriangle className="mb-4 h-12 w-12 text-warning-500" />
      <p className="text-lg font-medium">{message}</p>
      <p className="mt-1 text-sm text-gray-400">请检查网络连接后重试</p>
    </div>
  );
}
