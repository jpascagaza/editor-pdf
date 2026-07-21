def parse_page_ranges(ranges_str, total_pages):
    all_pages = set()
    try:
        parts = ranges_str.split(',')
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if '-' in part:
                start_str, end_str = part.split('-')
                start = int(start_str)
                end = int(end_str)
                for page_num in range(start, end + 1):
                    all_pages.add(page_num - 1)
            else:
                page_num = int(part)
                all_pages.add(page_num - 1)
    except ValueError:
        raise ValueError("Formato de rangos de páginas no válido.")
    
    sorted_pages = sorted([p for p in all_pages if 0 <= p < total_pages])
    
    if not sorted_pages:
        return []

    grouped_ranges = []
    current_group = [sorted_pages[0]]

    for i in range(1, len(sorted_pages)):
        if sorted_pages[i] == sorted_pages[i-1] + 1:
            current_group.append(sorted_pages[i])
        else:
            grouped_ranges.append(current_group)
            current_group = [sorted_pages[i]]
    
    grouped_ranges.append(current_group)

    return grouped_ranges