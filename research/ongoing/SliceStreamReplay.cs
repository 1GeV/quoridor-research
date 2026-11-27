// Independent replay of the unilateral streamed Quoridor proof format.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

internal static class Replay
{
    const int BoardCells = 81;
    const int StateCount = 2 * BoardCells * BoardCells;
    const int WallActionBase = StateCount + 3;
    const int LaneCount = 128;
    static readonly int[] DirectionColumns = { 1, -1, 0, 0 };
    static readonly int[] DirectionRows = { 0, 0, 1, -1 };
    static readonly sbyte[] EmptyBoard = CreateEmptyBoard();

    sealed class Tokens
    {
        readonly string Input;
        int Offset;

        public Tokens(string input) { Input = input; }
        public void SkipWhite()
        {
            while (Offset < Input.Length && Char.IsWhiteSpace(Input[Offset])) Offset++;
        }
        public char Peek()
        {
            SkipWhite();
            return Offset < Input.Length ? Input[Offset] : '\0';
        }
        public void Expect(char character)
        {
            Check(Peek() == character, "Malformed proof punctuation");
            Offset++;
        }
        public int Number()
        {
            SkipWhite();
            bool negative = Peek() == '-';
            if (negative) Offset++;
            int firstDigit = Offset;
            int value = 0;
            while (Offset < Input.Length && Input[Offset] >= '0' && Input[Offset] <= '9')
                value = checked(10 * value + Input[Offset++] - '0');
            Check(firstDigit < Offset, "Integer expected");
            return negative ? -value : value;
        }
        public void ExpectPartition()
        {
            Expect('{');
            SkipWhite();
            const string field = "\"partition\"";
            Check(Offset + field.Length <= Input.Length &&
                String.CompareOrdinal(Input, Offset, field, 0, field.Length) == 0, "Invalid partition record");
            Offset += field.Length;
            Expect(':');
        }
    }

    sealed class WallExit
    {
        public readonly uint Layout;
        public readonly int Wall;
        public readonly bool[] ARoute;
        public readonly bool[] BRoute;
        public WallExit(uint layout, int wall, bool[] aRoute, bool[] bRoute)
        {
            Layout = layout; Wall = wall; ARoute = aRoute; BRoute = bRoute;
        }
    }

    sealed class Seeds : IDisposable
    {
        readonly Dictionary<ulong, HashSet<int>> Pending = new Dictionary<ulong, HashSet<int>>();
        readonly Dictionary<uint, HashSet<int>> Loaded = new Dictionary<uint, HashSet<int>>();
        readonly BinaryWriter[] Lanes = new BinaryWriter[LaneCount];
        readonly bool[] Present = new bool[LaneCount];
        readonly string DirectoryPath;
        int ActiveLane = -1;
        bool FinalPhase;

        public Seeds(string basePath)
        {
            DirectoryPath = Path.Combine(basePath, ".replay-" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(DirectoryPath);
        }
        static int LaneOf(uint layout) { return (int)(unchecked(layout * 2654435761U) >> 25); }
        string FileAt(int lane) { return Path.Combine(DirectoryPath, lane.ToString(CultureInfo.InvariantCulture)); }
        public void Add(int walls, uint layout, int state)
        {
            Check(!FinalPhase, "Late proof obligation");
            if (walls > 0)
            {
                ulong key = ((ulong)walls << 32) | layout;
                HashSet<int> states;
                if (!Pending.TryGetValue(key, out states))
                    Pending.Add(key, states = new HashSet<int>());
                states.Add(state);
                return;
            }
            int lane = LaneOf(layout);
            if (!Present[lane])
            {
                Lanes[lane] = new BinaryWriter(new FileStream(FileAt(lane), FileMode.CreateNew, FileAccess.Write,
                    FileShare.None, 65536));
                Present[lane] = true;
            }
            Lanes[lane].Write(layout);
            Lanes[lane].Write(state);
        }
        public void StartLane(int lane)
        {
            Check(lane >= 0 && lane < LaneCount && Present[lane] && Pending.Count == 0 && Loaded.Count == 0,
                "An unverified obligation precedes this partition");
            if (!FinalPhase)
            {
                foreach (BinaryWriter writer in Lanes) if (writer != null) writer.Dispose();
                Array.Clear(Lanes, 0, Lanes.Length);
                FinalPhase = true;
            }
            using (var input = new BinaryReader(new FileStream(FileAt(lane), FileMode.Open, FileAccess.Read,
                FileShare.Read, 65536)))
            {
                while (input.BaseStream.Position < input.BaseStream.Length)
                {
                    uint layout = input.ReadUInt32();
                    int state = input.ReadInt32();
                    HashSet<int> states;
                    if (!Loaded.TryGetValue(layout, out states))
                        Loaded.Add(layout, states = new HashSet<int>());
                    states.Add(state);
                }
            }
            File.Delete(FileAt(lane));
            Present[lane] = false;
            ActiveLane = lane;
        }
        public HashSet<int> Take(int stock, uint layout)
        {
            HashSet<int> states;
            if (stock > 0)
            {
                ulong key = ((ulong)stock << 32) | layout;
                Check(!FinalPhase && Pending.TryGetValue(key, out states), "Unexpected layout group");
                Pending.TryGetValue(key, out states);
                Pending.Remove(key);
            }
            else
            {
                Check(ActiveLane == LaneOf(layout) && Loaded.TryGetValue(layout, out states),
                    "Unexpected final layout group");
                Loaded.TryGetValue(layout, out states);
                Loaded.Remove(layout);
            }
            return states;
        }
        public void CheckFinished()
        {
            Check(Pending.Count == 0 && Loaded.Count == 0 &&
                Array.IndexOf(Present, true) == -1, "Certificate lacks reachable states");
        }
        public void Dispose()
        {
            for (int lane = 0; lane < LaneCount; lane++)
            {
                if (Lanes[lane] != null) Lanes[lane].Dispose();
                if (Present[lane]) File.Delete(FileAt(lane));
            }
            Directory.Delete(DirectoryPath);
        }
    }

    static void Check(bool ok, string description)
    {
        if (!ok) throw new InvalidDataException(description);
    }

    static sbyte[] CreateEmptyBoard()
    {
        var result = new sbyte[4 * BoardCells];
        for (int p = 0; p < BoardCells; p++)
            for (int direction = 0; direction < 4; direction++)
            {
                int file = p % 9 + DirectionColumns[direction];
                int rank = p / 9 + DirectionRows[direction];
                result[4 * p + direction] = file >= 0 && file < 9 && rank >= 0 && rank < 9 ?
                    (sbyte)(9 * rank + file) : (sbyte)-1;
            }
        return result;
    }

    static void Install(sbyte[] board, int wall)
    {
        int square = 9 * (wall / 16) + (wall % 16) / 2;
        int direction = (wall & 1) == 0 ? 2 : 0;
        for (int count = 0; count < 2; count++)
        {
            int other = EmptyBoard[4 * square + direction];
            board[4 * square + direction] = -1;
            board[4 * other + (direction ^ 1)] = -1;
            square += direction == 2 ? 1 : 9;
        }
    }

    static bool Fits(int one, int other)
    {
        int oneRank = one / 16, oneFile = one % 16 / 2;
        int otherRank = other / 16, otherFile = other % 16 / 2;
        if ((one & 1) != (other & 1)) return oneRank != otherRank || oneFile != otherFile;
        if ((one & 1) == 0) return oneRank != otherRank || Math.Abs(oneFile - otherFile) >= 2;
        return oneFile != otherFile || Math.Abs(oneRank - otherRank) >= 2;
    }

    static bool[] Component(sbyte[] board, int goalRow, int[] queue)
    {
        var result = new bool[BoardCells];
        int size = 0;
        for (int file = 0; file < 9; file++)
        {
            int square = file + goalRow * 9;
            queue[size++] = square;
            result[square] = true;
        }
        for (int i = 0; i < size; i++)
            for (int direction = 0; direction < 4; direction++)
            {
                int next = board[4 * queue[i] + direction];
                if (next < 0 || result[next]) continue;
                result[next] = true;
                queue[size++] = next;
            }
        return result;
    }

    static int Encode(int a, int b, int side) { return 2 * (a * BoardCells + b) + side; }

    static int Destinations(sbyte[] board, int own, int other, int[] destinations)
    {
        int count = 0;
        for (int direction = 0; direction < 4; direction++)
        {
            int next = board[4 * own + direction];
            if (next < 0) continue;
            if (next != other)
            {
                destinations[count++] = next;
                continue;
            }
            int straight = board[4 * other + direction];
            if (straight >= 0)
            {
                destinations[count++] = straight;
                continue;
            }
            int perpendicular = direction < 2 ? 2 : 0;
            for (int d = perpendicular; d < perpendicular + 2; d++)
            {
                int diagonal = board[4 * other + d];
                if (diagonal >= 0) destinations[count++] = diagonal;
            }
        }
        return count;
    }

    static uint LayoutWith(uint layout, int depth, int newWall)
    {
        uint answer = 0;
        bool inserted = false;
        for (int i = depth - 1; i >= 0; i--)
        {
            uint slot = (layout >> (7 * i)) & 127;
            if (!inserted && newWall < slot)
            {
                answer = (answer << 7) | (uint)newWall;
                inserted = true;
            }
            answer = (answer << 7) | slot;
        }
        return inserted ? answer : (answer << 7) | (uint)newWall;
    }

    static List<WallExit> WallExits(sbyte[] board, int[] fixedWalls, int[] anchors, int depth, uint layout)
    {
        var result = new List<WallExit>();
        var queue = new int[BoardCells];
        for (int slot = 0; slot < 128; slot++)
        {
            bool fits = true;
            foreach (int existing in fixedWalls) if (!Fits(slot, existing)) { fits = false; break; }
            for (int i = 0; fits && i < depth; i++) if (!Fits(slot, anchors[i])) fits = false;
            if (!fits) continue;
            var after = (sbyte[])board.Clone();
            Install(after, slot);
            result.Add(new WallExit(LayoutWith(layout, depth, slot), slot,
                Component(after, 8, queue), Component(after, 0, queue)));
        }
        return result;
    }

    static int[] Integers(string line)
    {
        return Array.ConvertAll(line.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries),
            token => Int32.Parse(token, CultureInfo.InvariantCulture));
    }

    static void ReplayAll(string plan, string proof)
    {
        int winner, owner, stock;
        long expectedRows, expectedGroups, expectedGoals;
        int[] fixedWalls;
        int startStock = -1, startIndex = -1;
        uint startLayout = 0;
        bool oneSeed;
        using (var pending = new Seeds(Path.GetDirectoryName(Path.GetFullPath(proof))))
        {
            using (var reader = new StreamReader(plan))
            {
                int[] header = Integers(reader.ReadLine());
                Check(header.Length == 4 && (header[3] == 0 || header[3] == 1), "Malformed replay plan");
                winner = header[0]; owner = header[1]; stock = header[2];
                Check((winner == 0 || winner == 1) && (owner == 0 || owner == 1) && stock <= 4 && stock > 0,
                    "Unsupported replay scope");
                var totals = Array.ConvertAll(reader.ReadLine().Split(' '),
                    token => Int64.Parse(token, CultureInfo.InvariantCulture));
                Check(totals.Length == 3, "Malformed proof totals");
                expectedRows = totals[0]; expectedGroups = totals[1]; expectedGoals = totals[2];
                fixedWalls = Integers(reader.ReadLine());
                int seedCount = Int32.Parse(reader.ReadLine(), CultureInfo.InvariantCulture);
                Check(seedCount > 0, "Missing starting positions");
                oneSeed = header[3] != 0;
                Check(!oneSeed || seedCount == 1, "Root proof must contain a single seed");
                for (int i = 0; i < seedCount; i++)
                {
                    int[] seed = Integers(reader.ReadLine());
                    Check(seed.Length == 2 + stock - seed[0] && seed[0] >= 0 && seed[0] <= stock &&
                        seed[1] >= 0 && seed[1] < StateCount, "Invalid seed metadata");
                    uint layout = 0;
                    for (int e = 2; e < seed.Length; e++)
                    {
                        Check(seed[e] >= 0 && seed[e] < 128 && (e == 2 || seed[e] > seed[e-1]), "Invalid seed layout");
                        layout = (layout << 7) | (uint)seed[e];
                    }
                    pending.Add(seed[0], layout, seed[1]);
                    if (oneSeed) { startStock = seed[0]; startLayout = layout; startIndex = seed[1]; }
                }
                Check(reader.ReadLine() == null, "Unexpected replay plan input");
            }

            var entry = (sbyte[])EmptyBoard.Clone();
            foreach (int wall in fixedWalls) Install(entry, wall);
            var board = new sbyte[entry.Length];
            var anchors = new int[stock];
            var rank = new int[StateCount];
            var policy = new int[StateCount];
            var marked = new bool[StateCount];
            var todo = new int[StateCount];
            var destinations = new int[8];
            var levelRank = new int[stock+1];
            int previousStock = stock, startRank = -1;
            long rows = 0, groups = 0, edges = 0, goals = 0;
            using (var input = new StreamReader(proof, System.Text.Encoding.UTF8, true, 1 << 20))
            {
                string line;
                while ((line = input.ReadLine()) != null)
                {
                    var tokens = new Tokens(line);
                    if (tokens.Peek() == '{')
                    {
                        tokens.ExpectPartition();
                        pending.StartLane(tokens.Number());
                        tokens.Expect('}');
                        Check(tokens.Peek() == '\0', "Unexpected partition data");
                        previousStock = 0;
                        continue;
                    }
                    tokens.Expect('[');
                    int remaining = tokens.Number();
                    Check(remaining >= 0 && remaining <= previousStock, "Unordered wall-stock layers");
                    previousStock = remaining;
                    int added = stock - remaining;
                    tokens.Expect(',');
                    tokens.Expect('[');
                    uint layout = 0;
                    Array.Copy(entry, board, entry.Length);
                    for (int i = 0; i < added; i++)
                    {
                        if (i != 0) tokens.Expect(',');
                        int wall = tokens.Number();
                        Check(wall >= 0 && wall < 128 && (i == 0 || wall > anchors[i-1]), "Unordered layout");
                        anchors[i] = wall;
                        layout = (layout << 7) | (uint)wall;
                        Install(board, wall);
                    }
                    tokens.Expect(']');
                    tokens.Expect(',');
                    tokens.Expect('[');
                    int entries = 0;
                    do
                    {
                        if (entries != 0) tokens.Expect(',');
                        int id = tokens.Number(); tokens.Expect(',');
                        int declaredRank = tokens.Number(); tokens.Expect(',');
                        int chosen = tokens.Number();
                        Check(id >= 0 && id < StateCount && rank[id] == 0 && declaredRank > 0,
                            "Invalid or duplicate policy record");
                        Check((id & 1) != winner ? chosen == -1 :
                            (chosen >= 0 && chosen < StateCount) || chosen == StateCount + winner ||
                            (winner == owner && remaining > 0 && chosen >= WallActionBase && chosen < WallActionBase + 128),
                            "Invalid action label");
                        rank[id] = declaredRank;
                        policy[id] = chosen;
                        if (levelRank[remaining] < declaredRank) levelRank[remaining] = declaredRank;
                        entries++;
                    } while (tokens.Peek() == ',');
                    tokens.Expect(']');
                    tokens.Expect(']');
                    Check(tokens.Peek() == '\0', "Unexpected extra data");
                    HashSet<int> seeds = pending.Take(remaining, layout);
                    int size = 0;
                    foreach (int seed in seeds)
                    {
                        marked[seed] = true;
                        todo[size++] = seed;
                    }
                    Check(size > 0, "Empty policy group");
                    if (oneSeed && remaining == startStock && layout == startLayout)
                        startRank = rank[startIndex];
                    List<WallExit> legalWalls = remaining > 0 ? WallExits(board, fixedWalls, anchors, added, layout) : null;
                    for (int i = 0; i < size; i++)
                    {
                        int id = todo[i], ownSide = id & 1;
                        Check(rank[id] > 0, "Missing reachable state");
                        int a = id / 162, b = (id / 2) % 81;
                        int own = ownSide == 0 ? a : b, other = ownSide == 0 ? b : a;
                        int goal = ownSide == 0 ? 8 : 0;
                        Check(a != b && a / 9 != 8 && b / 9 != 0, "Non-live pawn position in policy");
                        int count = Destinations(board, own, other, destinations);
                        bool matched = false;
                        for (int d = 0; d < count; d++)
                        {
                            int destination = destinations[d];
                            if (destination / 9 == goal)
                            {
                                Check(ownSide == winner, "Opponent can reach its goal");
                                if (policy[id] == StateCount + winner && !matched)
                                {
                                    goals++; edges++; matched = true;
                                }
                                continue;
                            }
                            int child = ownSide == 0 ? Encode(destination, b, 1) : Encode(a, destination, 0);
                            if (ownSide == winner && policy[id] != child) continue;
                            Check(rank[child] > 0 && rank[child] < rank[id], "Pawn move does not decrease rank");
                            edges++; matched = true;
                            if (!marked[child]) { marked[child] = true; todo[size++] = child; }
                        }
                        if (remaining > 0 && ownSide == owner)
                        {
                            foreach (WallExit exit in legalWalls)
                            {
                                if (ownSide == winner && policy[id] != WallActionBase + exit.Wall) continue;
                                if (!exit.ARoute[a] || !exit.BRoute[b]) continue;
                                pending.Add(remaining - 1, exit.Layout, id ^ 1);
                                edges++; matched = true;
                            }
                        }
                        Check(matched, "No valid continuation");
                    }
                    Check(size == entries, "Extraneous policy states");
                    for (int i = 0; i < size; i++) { rank[todo[i]] = 0; marked[todo[i]] = false; }
                    rows += entries;
                    groups++;
                    if (groups % 100000 == 0)
                        Console.Error.WriteLine("Checked {0} layouts and {1} states", groups, rows);
                }
            }
            pending.CheckFinished();
            Check(rows == expectedRows && groups == expectedGroups && goals == expectedGoals,
                "Certificate totals do not match");
            int bound = 0;
            for (int i = 0; i <= stock; i++) bound += levelRank[i];
            if (oneSeed)
            {
                Check(startRank > 0, "Missing starting rank");
                bound = startRank;
                for (int i = 0; i < startStock; i++) bound += levelRank[i];
            }
            Console.WriteLine("{{\"full_rule_states\":{0},\"layout_groups\":{1},\"replayed_edges\":{2}," +
                "\"terminal_edges\":{3},\"half_turn_bound\":{4}}}", rows, groups, edges, goals, bound);
        }
    }

    public static int Main(string[] args)
    {
        if (args.Length != 2) return 2;
        try { ReplayAll(args[0], args[1]); return 0; }
        catch (Exception failure) { Console.Error.WriteLine(failure.ToString()); return 1; }
    }
}
