"""Week list, week numbering and page ordering."""
from datetime import date, timedelta


class Calendar:
    def __init__(self, year, week_start=0, day_pages=("day", "notes", "meeting", "meeting"),
                 edition="classic", has_weekly_reading=False):
        self.year = year
        self.ws = week_start
        self.has_weekly_reading = bool(has_weekly_reading)
        jan1, dec31 = date(year, 1, 1), date(year, 12, 31)
        start = jan1 - timedelta(days=(jan1.weekday() - week_start) % 7)
        # Every week that contains at least one day of the year, so every day gets pages
        # (e.g. Jan 1-3 2027 sit in ISO week 53 of 2026 and still need day pages).
        self.weeks = []
        m = start
        while m <= dec31:
            self.weeks.append(m)
            m += timedelta(days=7)
        self.nweeks = len(self.weeks)

        # Per-day page kinds: ('day',), ('notes',), ('meeting', k)
        self.n_meetings = day_pages.count("meeting")
        self.day_kinds, k = [], 0
        for p in day_pages:
            if p == "meeting":
                k += 1
                self.day_kinds.append(("meeting", k))
            else:
                self.day_kinds.append((p,))

        order = [("index",)]
        for mo in range(1, 13):
            order.append(("month", mo))
        if edition == "focus":
            # after the months, so the index + 12 months stay pages 0-12 in every edition
            order += [("setup",), ("restart",)]
        for i in range(self.nweeks):
            order.append(("week", i))
            if self.has_weekly_reading:
                order.append(("reading_week", i))
            for d in self.days_of_week(i):
                if d.year == year:
                    for kind in self.day_kinds:
                        order.append((kind[0], d) + kind[1:])
            order.append(("checkin", i))
        self.order = order
        self._index = {item: n for n, item in enumerate(order)}

    def pno(self, item):
        return self._index[item]

    def days_of_week(self, i):
        return [self.weeks[i] + timedelta(days=k) for k in range(7)]

    def week_index_of(self, d):
        i = (d - self.weeks[0]).days // 7
        return max(0, min(self.nweeks - 1, i))

    def week_number(self, i):
        """ISO week number for Monday-start weeks; US-style (week with Jan 1 = 1) for Sunday."""
        if self.ws == 0:
            return self.weeks[i].isocalendar()[1]
        return i + 1

    def primary_month(self, i):
        """Month a week 'belongs' to (its middle day), clamped into the year."""
        mid = self.weeks[i] + timedelta(days=3)
        if mid.year < self.year:
            return 1
        if mid.year > self.year:
            return 12
        return mid.month

    def ndays(self, mo):
        return (date(self.year + mo // 12, mo % 12 + 1, 1) - timedelta(days=1)).day
