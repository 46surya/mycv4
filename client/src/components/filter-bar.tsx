import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Search, Filter, X, Check } from "lucide-react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useState, useEffect } from "react";

interface FilterBarProps {
  searchPlaceholder?: string;
  searchValue?: string;
  onSearchChange?: (value: string) => void;
  filters?: Array<{
    label: string;
    options: Array<{ value: string; label: string }>;
    onChange: (value: string) => void;
    value?: string;
  }>;
  onReset?: () => void;
  onApply?: () => void;
  showApplyButton?: boolean;
}

export function FilterBar({
  searchPlaceholder = "Search...",
  searchValue,
  onSearchChange,
  filters = [],
  onReset,
  onApply,
  showApplyButton = false,
}: FilterBarProps) {
  const [localSearchValue, setLocalSearchValue] = useState(searchValue || "");

  useEffect(() => {
    setLocalSearchValue(searchValue || "");
  }, [searchValue]);

  const handleSearchChange = (value: string) => {
    setLocalSearchValue(value);
    onSearchChange?.(value);
  };

  return (
    <div className="flex flex-wrap items-center gap-3">
      <div className="relative flex-1 min-w-64">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder={searchPlaceholder}
          className="pl-9"
          value={localSearchValue}
          onChange={(e) => handleSearchChange(e.target.value)}
          data-testid="input-search"
        />
      </div>

      {filters.map((filter, index) => (
        <Select key={index} value={filter.value} onValueChange={filter.onChange}>
          <SelectTrigger className="w-48" data-testid={`select-filter-${index}`}>
            <SelectValue placeholder={filter.label} />
          </SelectTrigger>
          <SelectContent>
            {filter.options.map((option) => (
              <SelectItem key={option.value} value={option.value}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      ))}

      {showApplyButton && onApply && (
        <Button onClick={onApply} data-testid="button-apply-filters">
          <Check className="mr-2 h-4 w-4" data-testid="icon-check-apply" />
          Apply
        </Button>
      )}

      {onReset && (
        <Button variant="ghost" size="icon" onClick={onReset} data-testid="button-reset-filters">
          <X className="h-4 w-4" />
          <span className="sr-only">Reset filters</span>
        </Button>
      )}
    </div>
  );
}
